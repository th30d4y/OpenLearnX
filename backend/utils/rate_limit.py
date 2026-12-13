"""Small in-process sliding-window rate limiter.

Counters live in process memory, so limits apply per worker. That is enough to
blunt online guessing against login and signature endpoints; put a shared
limiter (reverse proxy or Redis) in front for multi-instance deployments.
"""
import threading
import time
from collections import defaultdict, deque
from functools import wraps

from flask import jsonify, request

_lock = threading.Lock()
_hits = defaultdict(deque)


def client_ip():
    forwarded = request.headers.get("X-Forwarded-For", "")
    return (forwarded.split(",")[0].strip() if forwarded else request.remote_addr) or "unknown"


def too_many(key, limit, window):
    """Record a hit for `key`; return True when it exceeds `limit` per `window` seconds."""
    now = time.monotonic()
    with _lock:
        q = _hits[key]
        while q and now - q[0] > window:
            q.popleft()
        if len(q) >= limit:
            return True
        q.append(now)
        return False


def is_blocked(key, limit, window):
    """Return True when `key` already has `limit` hits inside `window` seconds (records nothing)."""
    now = time.monotonic()
    with _lock:
        q = _hits[key]
        while q and now - q[0] > window:
            q.popleft()
        return len(q) >= limit


def rate_limit(limit, window, scope):
    """Allow at most `limit` calls per `window` seconds per client IP for `scope`."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if request.method != "OPTIONS" and too_many(f"{scope}:{client_ip()}", limit, window):
                response = jsonify({"success": False, "error": "Too many requests, try again later"})
                response.status_code = 429
                response.headers["Retry-After"] = str(window)
                return response
            return f(*args, **kwargs)
        return wrapper
    return decorator
