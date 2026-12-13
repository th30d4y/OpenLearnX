# syntax=docker/dockerfile:1.7

# ---------------------------------------------------------------------------
# Stage 1: frontend-builder — Next.js standalone production build (Node 26)
# Node 25+ no longer ships corepack, so pnpm is installed with npm (v9 matches
# the lockfile and the CI workflows).
# ---------------------------------------------------------------------------
FROM node:26-bookworm-slim@sha256:c54438ba7af5c051f986abcbd084d07111a0c442343f3c27941806a4dddcb57c AS frontend-builder

WORKDIR /app/frontend
# .npmrc (node-linker=hoisted) is required before install: with pnpm's default
# isolated linker, Next.js standalone tracing misses next's own deps
# (e.g. @swc/helpers) and `node server.js` crashes at startup (nginx 502).
COPY frontend/package.json frontend/pnpm-lock.yaml frontend/.npmrc ./

RUN --mount=type=cache,target=/root/.local/share/pnpm/store \
    npm install --global pnpm@9 && pnpm install --frozen-lockfile --ignore-scripts

COPY frontend/ ./
ENV NEXT_TELEMETRY_DISABLED=1
ARG NEXT_PUBLIC_BACKEND_URL=
ENV NEXT_PUBLIC_BACKEND_URL=${NEXT_PUBLIC_BACKEND_URL}

RUN pnpm run build

# ---------------------------------------------------------------------------
# Stage 2: backend-builder — Python 3.12 virtualenv with compiled wheels
# ---------------------------------------------------------------------------
FROM python:3.15-slim-bookworm@sha256:498829c717b1e59fc42f0e7865eafe4e04ca0f70a3769d4ae70ba218df54507c AS backend-builder

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:${PATH}"

COPY requirements.txt /tmp/requirements.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /tmp/requirements.txt

# ---------------------------------------------------------------------------
# Stage 3: runtime — Minimal non-root multi-service container (Node 22 + Py 3.12)
# ---------------------------------------------------------------------------
FROM python:3.15-slim-bookworm@sha256:498829c717b1e59fc42f0e7865eafe4e04ca0f70a3769d4ae70ba218df54507c AS runtime

LABEL org.opencontainers.image.title="OpenLearnX" \
      org.opencontainers.image.description="AI-powered interactive learning platform with Next.js, Flask, MongoDB, and optional Web3 certificates" \
      org.opencontainers.image.url="https://github.com/th30d4y/OpenLearnX" \
      org.opencontainers.image.source="https://github.com/th30d4y/OpenLearnX" \
      org.opencontainers.image.licenses="Apache-2.0"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TF_CPP_MIN_LOG_LEVEL=2 \
    NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    ENABLE_CODE_EXECUTION=false \
    PATH="/opt/venv/bin:${PATH}"

RUN apt-get update && apt-get upgrade -y && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        nginx \
        supervisor \
    && rm -rf /var/lib/apt/lists/*

# Consistent Node.js 22 runtime binary matching frontend-builder
COPY --from=frontend-builder /usr/local/bin/node /usr/local/bin/node

# Python virtualenv without build-essential or runtime pip
COPY --from=backend-builder /opt/venv /opt/venv
RUN rm -rf /opt/venv/lib/python3.*/site-packages/pip* \
           /opt/venv/lib/python3.*/ensurepip \
           /usr/local/lib/python3.*/site-packages/pip* \
           /usr/local/lib/python3.*/ensurepip

WORKDIR /app

COPY backend/ ./backend/
COPY --from=frontend-builder /app/frontend/.next/standalone ./frontend/
COPY --from=frontend-builder /app/frontend/.next/static ./frontend/.next/static
COPY --from=frontend-builder /app/frontend/public ./frontend/public

# Non-root user & writable runtime directories
RUN groupadd -g 10001 -r appuser \
    && useradd -u 10001 -r -g appuser -d /app -s /usr/sbin/nologin appuser \
    && mkdir -p /app/logs /app/uploads /var/log/supervisor /var/lib/nginx/body /var/lib/nginx/proxy /var/log/nginx /tmp/nginx \
    && chown -R appuser:appuser /app /var/log/supervisor /var/lib/nginx /var/log/nginx /tmp/nginx

# Nginx configuration (non-root port 8080, preserves /api/ prefix)
COPY <<'EOF' /etc/nginx/nginx.conf
worker_processes auto;
pid /tmp/nginx/nginx.pid;
error_log /var/log/nginx/error.log warn;

events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;
    access_log /var/log/nginx/access.log;

    client_body_temp_path /tmp/nginx/client_body;
    proxy_temp_path /tmp/nginx/proxy;
    fastcgi_temp_path /tmp/nginx/fastcgi;
    uwsgi_temp_path /tmp/nginx/uwsgi;
    scgi_temp_path /tmp/nginx/scgi;

    sendfile on;
    keepalive_timeout 65;

    server {
        listen 8080;
        server_name _;

        location / {
            proxy_pass http://127.0.0.1:3000;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
        }

        location /api/ {
            proxy_pass http://127.0.0.1:5000;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        location = /health {
            access_log off;
            return 200 "healthy\n";
            add_header Content-Type text/plain;
        }
    }
}
EOF

# Supervisor configuration (non-root appuser with graceful SIGTERM handling)
COPY <<'EOF' /etc/supervisor/conf.d/openlearnx.conf
[supervisord]
nodaemon=true
user=appuser
logfile=/var/log/supervisor/supervisord.log
pidfile=/tmp/supervisord.pid

[program:nginx]
command=/usr/sbin/nginx -g "daemon off;"
autostart=true
autorestart=true
stopsignal=QUIT
stopwaitsecs=10
stderr_logfile=/dev/stderr
stderr_logfile_maxbytes=0
stdout_logfile=/dev/stdout
stdout_logfile_maxbytes=0

[program:backend]
command=/opt/venv/bin/gunicorn --bind 127.0.0.1:5000 --workers 2 --timeout 120 --graceful-timeout 15 main:app
directory=/app/backend
autostart=true
autorestart=true
stopsignal=TERM
stopwaitsecs=15
stderr_logfile=/dev/stderr
stderr_logfile_maxbytes=0
stdout_logfile=/dev/stdout
stdout_logfile_maxbytes=0
environment=PYTHONPATH="/app/backend"

[program:frontend]
command=/usr/local/bin/node server.js
directory=/app/frontend
autostart=true
autorestart=true
stopsignal=TERM
stopwaitsecs=10
stderr_logfile=/dev/stderr
stderr_logfile_maxbytes=0
stdout_logfile=/dev/stdout
stdout_logfile_maxbytes=0
environment=PORT="3000",HOSTNAME="127.0.0.1"
EOF

COPY <<'EOF' /app/healthcheck.sh
#!/bin/sh
set -eu
curl -fsS http://127.0.0.1:8080/health >/dev/null
curl -fsS http://127.0.0.1:3000/ >/dev/null
curl -fsS http://127.0.0.1:5000/api/health >/dev/null
EOF

RUN chmod +x /app/healthcheck.sh

USER appuser
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=10s --start-period=45s --retries=3 \
  CMD /app/healthcheck.sh || exit 1

CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/openlearnx.conf"]
