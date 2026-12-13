import os
import asyncio
import logging
import uuid
import random
import string
from datetime import datetime, timedelta
from flask import Flask, jsonify, request, make_response, g
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity, create_access_token
from dotenv import load_dotenv
from pymongo import MongoClient
from bson import ObjectId
import hashlib
import time
import signal
import io
from contextlib import redirect_stdout, redirect_stderr
import base64
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
import secrets
import re
import json
import jwt as pyjwt

try:
    import psutil
except Exception:
    psutil = None

# Load environment variables
load_dotenv()

# Services
from mongo_service import MongoService
from web3_service import Web3Service

# ✅ CORRECTED: Import dashboard blueprint with comprehensive endpoints
try:
    from routes.dashboard import bp as dashboard_bp
    DASHBOARD_AVAILABLE = True
    print("✅ Dashboard routes with comprehensive analytics available")
except ImportError:
    dashboard_bp = None
    DASHBOARD_AVAILABLE = False
    print("⚠️ Dashboard routes not available")

# ✅ Public modules/lessons endpoints for course pages
try:
    from routes.modules_public import bp as modules_public_bp
    MODULES_PUBLIC_AVAILABLE = True
    print("✅ Public modules routes available")
except ImportError:
    modules_public_bp = None
    MODULES_PUBLIC_AVAILABLE = False
    print("⚠️ Public modules routes not available")

# ✅ CRITICAL: Import certificate blueprint
try:
    from routes.certificate import bp as certificate_bp
    CERTIFICATE_BLUEPRINT_AVAILABLE = True
    print("✅ Certificate blueprint with all fixes available")
except ImportError:
    certificate_bp = None
    CERTIFICATE_BLUEPRINT_AVAILABLE = False
    print("❌ Certificate blueprint not available - check routes/certificate.py")

# Blueprints - Updated order and error handling
blueprints_to_register = [
    ('auth', '/api/auth'),
    ('test_flow', '/api/test'),
    ('certificate', '/api/certificate'),  # ✅ Use blueprint version
    ('dashboard', '/api/dashboard'),
    ('courses', '/api/courses'),
    ('modules_public', '/api/modules'),
    ('quizzes', '/api/quizzes'),
    ('admin', '/api/admin'),
    ('exam', '/api/exam'),
    ('compiler', '/api/compiler'),
    ('adaptive_quiz', '/api/adaptive-quiz'),
]

# Optional services with better error handling
services_status = {}

try:
    from services.wallet_service import wallet_service
    services_status['wallet'] = True
except ImportError as e:
    wallet_service = None
    services_status['wallet'] = False
    print(f"⚠️ Wallet service unavailable: {str(e)}")

try:
    from services.real_compiler_service import real_compiler_service
    services_status['compiler'] = True
except ImportError as e:
    real_compiler_service = None
    services_status['compiler'] = False
    print(f"⚠️ Real compiler service unavailable: {str(e)}")

# ✅ AI Quiz Service Integration with graceful fallback
try:
    from services.ai_quiz_service import AdaptiveQuizMasterLLM
    ai_service = AdaptiveQuizMasterLLM()
    services_status['ai_quiz'] = True
    print("🤖 AI Quiz Service initialized successfully")
except Exception as e:
    ai_service = None
    services_status['ai_quiz'] = False
    print(f"⚠️ AI Quiz Service unavailable: {str(e)}")
    print("🔄 Server will continue without AI features")

# Utility functions
def generate_room_code(length=6):
    """Generate unique room code"""
    return ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(length))

def check_docker_availability():
    """Check if Docker is available"""
    try:
        import docker
        docker.from_env().ping()
        return True
    except Exception:
        return False

# ✅ ENHANCED: Flask app configuration with your .env variables
app = Flask(__name__)

class MissingSecretError(ValueError):
    """Raised when a required secret is not set in environment variables."""
    pass

def get_required_secret(env_var: str, description: str) -> str:
    """
    Get required secret from environment.
    
    Args:
        env_var: Name of the environment variable
        description: Human-readable description of the secret
        
    Returns:
        The secret value from the environment
        
    Raises:
        MissingSecretError: If the environment variable is not set
    """
    value = os.getenv(env_var)
    if not value:
        raise MissingSecretError(f"{description} ({env_var}) must be set in environment variables for security. Do not use default values for secrets.")
    return value

def get_dev_fallback_secret(name: str) -> str:
    """
    Generate a persistent random secret for development use only.
    
    Stores the secret in a file in the system temp directory to persist across restarts.
    Files are created with restrictive permissions (0600) to limit access.
    
    Args:
        name: Unique identifier for this secret (used in filename)
        
    Returns:
        A 64-character hex string (32 bytes of randomness)
        
    Security Note:
        These secrets are stored in temp files and should only be used for development.
        In production, always set proper secrets via environment variables.
    """
    import tempfile
    import stat
    secret_file = os.path.join(tempfile.gettempdir(), f'.openlearnx_dev_{name}')
    try:
        if os.path.exists(secret_file):
            with open(secret_file, 'r') as f:
                return f.read().strip()
    except Exception:
        pass
    # Generate new secret and persist it
    new_secret = os.urandom(32).hex()
    try:
        # Create with 0600 from the start (no window with the default umask) and
        # O_EXCL so an existing file or symlink at this predictable path is never reused.
        fd = os.open(secret_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, stat.S_IRUSR | stat.S_IWUSR)
        with os.fdopen(fd, 'w') as f:
            f.write(new_secret)
    except Exception:
        pass  # If we can't persist, just return the generated secret
    return new_secret

# Validate required secrets at startup
try:
    _secret_key = get_required_secret('SECRET_KEY', 'Flask secret key')
    _jwt_secret_key = get_required_secret('JWT_SECRET_KEY', 'JWT secret key')
    _admin_token = get_required_secret('ADMIN_TOKEN', 'Admin authentication token')
except MissingSecretError as e:
    if os.getenv('FLASK_ENV', '').strip().lower() != 'development':
        # Never run a non-development deployment on auto-generated secrets.
        raise
    print(f"⚠️ SECURITY WARNING: {e}")
    print("⚠️ Using persistent development secrets. Set proper secrets in production!")
    _secret_key = os.getenv('SECRET_KEY') or get_dev_fallback_secret('secret_key')
    _jwt_secret_key = os.getenv('JWT_SECRET_KEY') or get_dev_fallback_secret('jwt_secret_key')
    _admin_token = os.getenv('ADMIN_TOKEN') or get_dev_fallback_secret('admin_token')

app.config.update(
    SECRET_KEY=_secret_key,
    MONGODB_URI=os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'),
    WEB3_PROVIDER_URL=os.getenv('WEB3_PROVIDER_URL', 'http://127.0.0.1:8545'),
    CONTRACT_ADDRESS=os.getenv('CONTRACT_ADDRESS', '0x739f0aCef964f87Bc7974D972a811f8417d74B4C'),
    DEPLOYER_PRIVATE_KEY=os.getenv('DEPLOYER_PRIVATE_KEY'),
    MINTER_PRIVATE_KEY=os.getenv('MINTER_PRIVATE_KEY'),
    ADMIN_TOKEN=_admin_token,
    # ✅ JWT Configuration from your .env
    JWT_SECRET_KEY=_jwt_secret_key,
    JWT_ACCESS_TOKEN_EXPIRES=timedelta(hours=int(os.getenv('JWT_EXPIRATION_HOURS', 168))),
    # ✅ IPFS Configuration from your .env
    IPFS_GATEWAY=os.getenv('IPFS_GATEWAY', 'https://ipfs.infura.io:5001'),
    IPFS_PROJECT_ID=os.getenv('IPFS_PROJECT_ID'),
    IPFS_PROJECT_SECRET=os.getenv('IPFS_PROJECT_SECRET'),
    # ✅ Server Configuration from your .env
    PORT=int(os.getenv('PORT', 5000)),
    HOST=os.getenv('HOST', '0.0.0.0'),
    # ✅ Dashboard specific configs
    DASHBOARD_CACHE_TIMEOUT=int(os.getenv('DASHBOARD_CACHE_TIMEOUT', 300)),
    MAX_ACTIVITY_RECORDS=int(os.getenv('MAX_ACTIVITY_RECORDS', 1000)),
    # ✅ Certificate encryption key
    AES_ENCRYPTION_KEY=os.getenv('AES_ENCRYPTION_KEY')
)

# ✅ Initialize JWT with your configuration
jwt = JWTManager(app)

# ✅ ENHANCED CORS configuration - Allow all localhost ports for development
CORS(app, resources={r"/api/*": {
    "origins": [
        "http://localhost:3000", 
        "http://localhost:3001",
        "http://localhost:3002",
        "http://localhost:3003",
        "http://localhost:3004",
        "http://localhost:3005",
        "http://localhost:3006",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:3002",
        "http://127.0.0.1:3003",
        "http://127.0.0.1:3004",
        "http://127.0.0.1:3005",
        "http://127.0.0.1:3006",
        "https://openlearnx.vercel.app",
        *[o.strip() for o in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",") if o.strip()],
    ],
    "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH", "HEAD"],
    "allow_headers": [
        "Content-Type", 
        "Authorization", 
        "Accept", 
        "Origin", 
        "X-Requested-With",
        "X-User-ID",
        "X-Session-Token",
        "X-Firebase-Token"
    ],
    "expose_headers": ["Authorization", "X-Total-Count", "X-Rate-Limit", "Content-Type"],
    "supports_credentials": True,
    "max_age": 3600
}})

# CORS preflight (OPTIONS) is answered by flask-cors using the origin allow-list above.
# Do not hand-roll a handler that reflects arbitrary Origin values with credentials.


SUSPICIOUS_PAYLOAD_PATTERNS = [
    re.compile(r"(<script|javascript:|onerror=|onload=)", re.IGNORECASE),
    re.compile(r"(\$where|\$regex|\$ne|\$gt|\$lt|\$or)", re.IGNORECASE),
    re.compile(r"(union\s+select|drop\s+table|insert\s+into|delete\s+from)", re.IGNORECASE),
    re.compile(r"(\.\./|%2e%2e%2f|/etc/passwd)", re.IGNORECASE)
]


# Routes whose bodies are user-written source code. HTML, SQL and file paths are
# normal there, so the pattern scan would only produce false positives.
CODE_SUBMISSION_PATH_PREFIXES = (
    "/api/compiler",
    "/api/exam/submit-solution",
)


def _is_code_submission_path(path):
    return any(path.startswith(prefix) for prefix in CODE_SUBMISSION_PATH_PREFIXES)


def _get_client_ip():
    """Client IP for firewall rules and audit logs.

    X-Forwarded-For is client-controlled, so it is only honoured when the
    deployment explicitly says it runs behind a trusted proxy
    (TRUST_PROXY_HEADERS=true). Otherwise the socket address is used.
    """
    if os.getenv("TRUST_PROXY_HEADERS", "").strip().lower() in {"1", "true", "yes"}:
        forwarded = request.headers.get("X-Forwarded-For", "")
        if forwarded:
            return forwarded.split(",")[0].strip()
    return request.remote_addr or "unknown"


def _detect_suspicious_payload(payload_text):
    if not payload_text:
        return []
    matches = []
    for pattern in SUSPICIOUS_PAYLOAD_PATTERNS:
        if pattern.search(payload_text):
            matches.append(pattern.pattern)
    return matches


def _infer_event_type(path, method, status_code, suspicious=False):
    if suspicious:
        return "suspicious_payload"
    if status_code == 403:
        return "forbidden_access"
    if "/api/auth/register" in path:
        return "signup"
    if "/api/auth/login" in path or "/api/auth/verify" in path or "/api/auth/wallet-login" in path:
        return "signin"
    if "/api/admin" in path:
        return "admin_panel"
    if "join" in path or "enroll" in path:
        return "course_join"
    if "attend" in path:
        return "attendance"
    if method == "GET":
        return "page_visit"
    return "api_activity"


def _firewall_rule_matches(rule, ip, method, path):
    rule_ip = (rule.get("ip") or "").strip()
    rule_method = (rule.get("method") or "").strip().upper()
    path_pattern = (rule.get("path_pattern") or "").strip()

    if rule_ip and rule_ip != ip:
        return False
    if rule_method and rule_method != method.upper():
        return False
    if path_pattern and path_pattern not in path:
        return False
    return True


# Firewall rules change rarely; cache them briefly instead of querying MongoDB
# on every request. Rule edits take effect within this many seconds.
FIREWALL_CACHE_TTL_SECONDS = 5
_firewall_cache = {"rules": None, "loaded_at": 0.0}


@app.before_request
def enforce_manual_firewall_rules():
    """Apply admin-defined firewall rules only when manually configured."""
    if request.method == "OPTIONS":
        return None

    # Keep firewall rule management reachable so admins can recover from bad rules.
    if request.path.startswith("/api/admin/firewall"):
        return None

    try:
        db = get_db()
        if db is None:
            return None

        ip = _get_client_ip()
        method = request.method
        path = request.path

        now = time.time()
        if _firewall_cache["rules"] is None or now - _firewall_cache["loaded_at"] > FIREWALL_CACHE_TTL_SECONDS:
            _firewall_cache["rules"] = list(db.firewall_rules.find({"enabled": True}).sort("created_at", 1))
            _firewall_cache["loaded_at"] = now
        rules = _firewall_cache["rules"]
        for rule in rules:
            if not _firewall_rule_matches(rule, ip, method, path):
                continue

            action = (rule.get("action") or "block").strip().lower()
            if action == "allow":
                return None

            # Manual block rule matched.
            db.security_logs.insert_one({
                "timestamp": datetime.utcnow(),
                "event_type": "firewall_block",
                "action": f"{method} {path}",
                "status_code": 403,
                "severity": "warning",
                "path": path,
                "method": method,
                "ip": ip,
                "user_agent": request.headers.get("User-Agent", ""),
                "metadata": {
                    "rule_id": str(rule.get("_id")),
                    "rule_name": rule.get("name", ""),
                    "reason": "manual_firewall_rule"
                }
            })

            return jsonify({"error": "Blocked by firewall rule"}), 403
    except Exception as e:
        logger.debug(f"Firewall check skipped: {e}")

    return None


_SENSITIVE_KEY_RE = re.compile(
    r"pass(word|wd)?|secret|token|signature|private_?key|api_?key|authorization|cookie|^(otp|pin)$",
    re.IGNORECASE,
)
_SENSITIVE_TEXT_RE = re.compile(
    r'("?(?:[\w-]*(?:pass(?:word|wd)?|secret|token|signature|private_?key|api_?key|otp)[\w-]*)"?\s*[:=]\s*)("[^"]*"|[^&,\s}]+)',
    re.IGNORECASE,
)


def _redact_value(value):
    """Recursively mask values stored under sensitive-looking keys."""
    if isinstance(value, dict):
        return {
            k: "[redacted]" if _SENSITIVE_KEY_RE.search(str(k)) else _redact_value(v)
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [_redact_value(v) for v in value]
    return value


def _redact_text(text):
    """Mask sensitive key/value pairs in raw JSON or form-encoded text."""
    if not text:
        return text
    return _SENSITIVE_TEXT_RE.sub(lambda m: m.group(1) + '"[redacted]"', text)


@app.before_request
def capture_request_start_and_payload():
    g.request_start_time = time.time()
    g.suspicious_matches = []
    if request.method == "OPTIONS":
        return None

    try:
        raw_payload = request.get_data(cache=True, as_text=True)[:4000]
    except Exception:
        raw_payload = ""

    request_json = None
    try:
        request_json = request.get_json(silent=True)
    except Exception:
        request_json = None

    request_form = {}
    try:
        request_form = {k: request.form.get(k) for k in request.form.keys()}
    except Exception:
        request_form = {}

    request_headers = {}
    try:
        for key, value in request.headers.items():
            lower = key.lower()
            if lower in {"authorization", "cookie", "set-cookie"}:
                request_headers[key] = "[redacted]"
            else:
                request_headers[key] = value
    except Exception:
        request_headers = {}

    g.request_payload_preview = raw_payload
    g.request_json_payload = request_json
    g.request_form_payload = request_form
    g.request_headers_snapshot = request_headers

    if not _is_code_submission_path(request.path):
        g.suspicious_matches = _detect_suspicious_payload(raw_payload)


@app.after_request
def write_request_audit_log(response):
    try:
        db = get_db()
        if db is None:
            return response

        start = getattr(g, "request_start_time", None)
        duration_ms = int((time.time() - start) * 1000) if start else 0

        ip = _get_client_ip()
        suspicious_matches = getattr(g, "suspicious_matches", [])
        suspicious = len(suspicious_matches) > 0
        request_payload_preview = getattr(g, "request_payload_preview", "")
        request_json_payload = getattr(g, "request_json_payload", None)
        request_form_payload = getattr(g, "request_form_payload", {})
        request_headers_snapshot = getattr(g, "request_headers_snapshot", {})

        auth_user_id = None
        auth_wallet_address = None
        auth_email = None
        try:
            auth_header = request.headers.get("Authorization", "")
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ", 1)[1]
                jwt_secret = app.config.get('JWT_SECRET_KEY')
                if jwt_secret:
                    decoded = pyjwt.decode(
                        token,
                        jwt_secret,
                        algorithms=["HS256"],
                    )
                    auth_user_id = decoded.get("user_id") or decoded.get("sub") or decoded.get("uid")
                    auth_wallet_address = decoded.get("wallet_address")
                    auth_email = decoded.get("email")
                else:
                    auth_user_id = None
        except Exception:
            auth_user_id = None

        response_body_preview = ""
        try:
            response_body_preview = response.get_data(as_text=True)[:4000]
        except Exception:
            response_body_preview = ""

        response_content_type = response.headers.get("Content-Type", "")
        parsed_response_json = None
        if response_body_preview and "json" in response_content_type.lower():
            try:
                parsed_response_json = json.loads(response_body_preview)
            except Exception:
                parsed_response_json = None

        system_usage = {}
        if psutil is not None:
            try:
                vm = psutil.virtual_memory()
                system_usage = {
                    "cpu_percent": psutil.cpu_percent(interval=None),
                    "memory_percent": vm.percent,
                    "memory_used_mb": round(vm.used / (1024 * 1024), 2),
                    "memory_available_mb": round(vm.available / (1024 * 1024), 2),
                }
            except Exception:
                system_usage = {}

        event_type = _infer_event_type(request.path, request.method, response.status_code, suspicious=suspicious)
        action = f"{request.method} {request.path}"

        log_doc = {
            "timestamp": datetime.utcnow(),
            "event_type": event_type,
            "action": action,
            "status_code": int(response.status_code),
            "severity": "warning" if suspicious or response.status_code >= 400 else "info",
            "path": request.path,
            "method": request.method,
            "query": dict(request.args),
            "ip": ip,
            "user_agent": request.headers.get("User-Agent", ""),
            "origin": request.headers.get("Origin", ""),
            "duration_ms": duration_ms,
            "metadata": {
                "suspicious_matches": suspicious_matches,
                "content_type": request.headers.get("Content-Type", ""),
                "request_body": _redact_text(request_payload_preview),
                "response_body": _redact_text(response_body_preview),
                "request_details": {
                    "query": _redact_value(dict(request.args)),
                    "json": _redact_value(request_json_payload),
                    "form": _redact_value(request_form_payload),
                    "headers": _redact_value(request_headers_snapshot),
                    "content_length": request.content_length,
                },
                "response_details": {
                    "content_type": response_content_type,
                    "content_length": response.calculate_content_length(),
                    "json": _redact_value(parsed_response_json),
                },
                "usage": system_usage,
                "duration_ms": duration_ms,
                "auth_user_id": auth_user_id,
                "auth_wallet_address": auth_wallet_address,
                "auth_email": auth_email,
            }
        }

        db.security_logs.insert_one(log_doc)
    except Exception as e:
        logger.debug(f"Audit log write skipped: {e}")

    return response

# Enhanced logging with your configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('openlearnx.log')
    ]
)
logger = logging.getLogger(__name__)

# ✅ ENHANCED: Initialize services with your environment configuration
def initialize_services():
    """Initialize all services with your environment configuration"""
    services_initialized = {}
    
    # MongoDB Service with your URI
    try:
        mongo_service = MongoService(app.config['MONGODB_URI'])
        app.config['MONGO_SERVICE'] = mongo_service
        services_initialized['mongodb'] = True
        logger.info(f"✅ MongoService initialized with URI: {app.config['MONGODB_URI']}")
    except Exception as e:
        services_initialized['mongodb'] = False
        logger.error(f"❌ Failed MongoService init: {e}")

    # Web3 Service with your Anvil configuration
    try:
        web3_service = Web3Service(app.config['WEB3_PROVIDER_URL'], app.config['CONTRACT_ADDRESS'])
        app.config['WEB3_SERVICE'] = web3_service
        services_initialized['web3'] = True
        logger.info(f"✅ Web3Service initialized with Anvil: {app.config['WEB3_PROVIDER_URL']}")
        logger.info(f"✅ Contract Address: {app.config['CONTRACT_ADDRESS']}")
    except Exception as e:
        services_initialized['web3'] = False
        logger.error(f"❌ Failed Web3Service init: {e}")
    
    # Optional services
    if services_status['wallet']:
        app.config['WALLET_SERVICE'] = wallet_service
        logger.info("✅ Wallet service configured")
    if services_status['compiler']:
        app.config['REAL_COMPILER_SERVICE'] = real_compiler_service
        logger.info("✅ Real compiler service configured")
    if services_status['ai_quiz']:
        app.config['AI_QUIZ_SERVICE'] = ai_service
        logger.info("✅ AI Quiz service configured")
    
    return services_initialized

# Initialize services
service_status = initialize_services()

# ✅ ENHANCED: Dynamic blueprint registration with better error handling
def register_blueprints():
    """Register all blueprints with enhanced error handling"""
    blueprints_registered = []
    blueprints_failed = []
    
    blueprint_modules = {}
    
    # Import blueprints dynamically
    for bp_name, prefix in blueprints_to_register:
        try:
            if bp_name == 'dashboard' and not DASHBOARD_AVAILABLE:
                print(f"⚠️ Skipping {bp_name} - not available")
                continue
            
            if bp_name == 'certificate':
                if CERTIFICATE_BLUEPRINT_AVAILABLE:
                    blueprint_modules[bp_name] = (certificate_bp, prefix)
                    print(f"✅ Certificate blueprint loaded")
                else:
                    print(f"❌ Skipping certificate blueprint - not available")
                    continue
            else:
                module = __import__(f'routes.{bp_name}', fromlist=['bp'])
                blueprint_modules[bp_name] = (module.bp, prefix)
            
        except ImportError as e:
            blueprints_failed.append((prefix, f"Import error: {str(e)}"))
            logger.error(f"❌ Failed to import {bp_name}: {e}")
            continue
    
    # Register imported blueprints
    for bp_name, (blueprint, prefix) in blueprint_modules.items():
        try:
            app.register_blueprint(blueprint, url_prefix=prefix)
            blueprints_registered.append(prefix)
            logger.info(f"✅ Registered blueprint {prefix}")
        except Exception as e:
            blueprints_failed.append((prefix, str(e)))
            logger.error(f"❌ Blueprint {prefix} registration failed: {e}")
    
    return blueprints_registered, blueprints_failed

# Register blueprints
blueprints_registered, blueprints_failed = register_blueprints()

# ✅ FIXED: Database connection with proper None handling
_mongo_client = None


def get_db():
    """Get MongoDB database connection"""
    global _mongo_client
    try:
        # MongoClient is thread-safe and pools connections; create it once.
        if _mongo_client is None:
            _mongo_client = MongoClient(app.config['MONGODB_URI'])
        db = _mongo_client.openlearnx
        # Test the connection
        db.command('ismaster')
        return db
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return None


def ensure_indexes():
    """Create indexes for the fields the routes filter on.

    Non-unique on purpose for the specs below: existing data may already
    contain duplicates, and create_index is a no-op when the index exists.
    The user_profiles.username_normalized index added after the loop is the
    one exception: it must be unique (partial, see below).
    """
    database = get_db()
    if database is None:
        return
    specs = [
        ("users", [("email", 1)]),
        ("users", [("wallet_address", 1)]),
        ("courses", [("id", 1)]),
        ("modules", [("course_id", 1)]),
        ("lessons", [("module_id", 1)]),
        ("lessons", [("course_id", 1), ("id", 1)]),
        ("user_courses", [("user_id", 1), ("course_id", 1)]),
        ("security_logs", [("timestamp", -1)]),
    ]
    for collection, keys in specs:
        try:
            database[collection].create_index(keys, background=True)
        except Exception as e:
            logger.warning(f"Could not create index {keys} on {collection}: {e}")

    # Unique, partial on string values so profiles without a username are
    # not indexed. This is what makes concurrent username claims race-safe;
    # the /set-username route also ensures it lazily. Creation can fail if
    # legacy data already contains case-variant duplicates, in which case
    # the route-level normalised check still applies.
    try:
        database["user_profiles"].create_index(
            "username_normalized",
            unique=True,
            partialFilterExpression={"username_normalized": {"$type": "string"}},
            background=True,
            name="uniq_username_normalized",
        )
    except Exception as e:
        logger.warning(f"Could not create unique username index: {e}")


try:
    ensure_indexes()
except Exception as e:
    logger.warning(f"Index creation skipped: {e}")

# ===================================================================
# ✅ REMOVED ALL CERTIFICATE ROUTES - NOW USING BLUEPRINT
# Certificate routes have been moved to routes/certificate.py blueprint
# This eliminates conflicts and async event loop issues
# ===================================================================

# ✅ ADD WALLET AUTHENTICATION ENDPOINT (Keep this in main app)
@app.route('/api/auth/wallet-login', methods=['POST', 'OPTIONS'])
def wallet_login():
    """Authenticate user with wallet signature.

    GHSA-6jh7-q9mf-9p28: the previous implementation called a stub that
    returned True unconditionally. This endpoint now performs real
    ecrecover-based signature verification using the same approach as
    POST /api/auth/verify (routes/auth.py).

    Expected request body:
        address   — the wallet address claiming ownership
        signature — the hex signature produced by MetaMask personal_sign
        message   — the original plaintext that was signed
    """
    if request.method == "OPTIONS":
        return jsonify({'status': 'ok'})

    try:
        data = request.get_json(silent=True) or {}
        address = (data.get('address') or '').strip()
        signature = (data.get('signature') or '').strip()
        message = (data.get('message') or '').strip()

        if not address or not signature or not message:
            return jsonify({"error": "address, signature, and message are required"}), 400

        # Cryptographic signature verification — recover the signer address
        # from the EIP-191 personal_sign hash and compare to the claimed address.
        try:
            from eth_account.messages import encode_defunct
            from web3 import Web3 as _Web3
            msg_hash = encode_defunct(text=message)
            recovered = _Web3().eth.account.recover_message(msg_hash, signature=signature)
            if recovered.lower() != address.lower():
                logger.warning(f"Wallet login: signature mismatch — claimed {address}, recovered {recovered}")
                return jsonify({"error": "Invalid signature"}), 401
        except Exception as e:
            logger.error(f"Wallet login: signature verification error: {e}")
            return jsonify({"error": "Invalid signature"}), 401

        db = get_db()
        if db is None:
            return jsonify({"error": "Database connection failed"}), 500

        user = db.users.find_one({"wallet_address": address})
        if user is None:
            user_id = str(uuid.uuid4())
            db.users.insert_one({
                "user_id": user_id,
                "wallet_address": address,
                "login_method": "wallet",
                "created_at": datetime.now().isoformat(),
                "last_login": datetime.now().isoformat(),
            })
        else:
            user_id = user['user_id']
            db.users.update_one(
                {"wallet_address": address},
                {"$set": {"last_login": datetime.now().isoformat()}}
            )

        token = create_access_token(identity=user_id)
        return jsonify({
            "success": True,
            "message": "Wallet authentication successful",
            "token": token,
            "user": {
                "user_id": user_id,
                "wallet_address": address,
                "login_method": "wallet",
            },
        })

    except Exception as e:
        logger.error(f"Wallet login error: {e}")
        return jsonify({"error": "Authentication failed"}), 500

# ===================================================================
# ✅ HEALTH ENDPOINTS
# ===================================================================

@app.route('/')
def health_root():
    return jsonify({
        "status": "OpenLearnX Professional Dashboard API",
        "version": "5.0.0 - BLUEPRINT-BASED CERTIFICATE SYSTEM",
        "timestamp": datetime.now().isoformat(),
        "features": {
            "mongodb": service_status.get('mongodb', False),
            "web3": service_status.get('web3', False),
            "wallet": services_status['wallet'],
            "compiler": services_status['compiler'],
            "ai_quiz_service": services_status['ai_quiz'],
            "comprehensive_dashboard": DASHBOARD_AVAILABLE,
            "certificate_system": CERTIFICATE_BLUEPRINT_AVAILABLE,  # ✅ Blueprint-based
            "unique_certificate_urls": CERTIFICATE_BLUEPRINT_AVAILABLE,
            "certificate_sharing": CERTIFICATE_BLUEPRINT_AVAILABLE,
            "aes256_encryption": CERTIFICATE_BLUEPRINT_AVAILABLE
        },
        "endpoints": {
            "comprehensive_stats": "/api/dashboard/comprehensive-stats",
            "certificates": "/api/certificate/mint",  # ✅ Blueprint endpoint
            "certificate_test": "/api/certificate/test-db",  # ✅ Blueprint endpoint
            "unique_certificates": "/certificate/<share_code>",
            "health": "/api/health"
        }
    })

@app.route('/api/health')
def api_health():
    db = get_db()
    db_status = "connected" if db is not None else "disconnected"
    
    collections_count = {}
    if db is not None:
        try:
            db.command('ismaster')
            collections_count = {
                "users": db.users.count_documents({}),
                "user_stats": db.user_stats.count_documents({}),
                "user_courses": db.user_courses.count_documents({}),
                "user_quizzes": db.user_quizzes.count_documents({}),
                "user_submissions": db.user_submissions.count_documents({}),
                "user_achievements": db.user_achievements.count_documents({}),
                "certificates": db.certificates.count_documents({})
            }
        except Exception as e:
            db_status = f"error: {str(e)}"
            collections_count = {}
    
    status = "healthy" if service_status.get('mongodb') else "degraded"
    
    return jsonify({
        "status": status,
        "services": {
            "mongodb": db_status,
            "web3": service_status.get('web3', False),
            "wallet": services_status['wallet'],
            "compiler": services_status['compiler'],
            "ai_quiz_service": services_status['ai_quiz'],
            "comprehensive_dashboard": DASHBOARD_AVAILABLE,
            "certificate_system": CERTIFICATE_BLUEPRINT_AVAILABLE,  # ✅ Blueprint status
            "unique_urls": CERTIFICATE_BLUEPRINT_AVAILABLE,
            "share_tracking": CERTIFICATE_BLUEPRINT_AVAILABLE,
            "aes256_encryption": CERTIFICATE_BLUEPRINT_AVAILABLE
        },
        "collections": collections_count,
        "blueprints_registered": blueprints_registered,
        "blueprints_failed": blueprints_failed,
        "version": "5.0.0-blueprint-based-certificates"
    }), 200 if status == "healthy" else 503

# ===================================================================
# ✅ ERROR HANDLERS
# ===================================================================

@app.errorhandler(404)
def not_found(e):
    return jsonify({
        "error": "Endpoint not found",
        "path": request.path,
        "method": request.method,
        "available_endpoints": [
            "/api/dashboard/comprehensive-stats",
            "/api/certificate/mint",       # ✅ Blueprint endpoint
            "/api/certificate/test-db",    # ✅ Blueprint endpoint
            "/api/certificate/<id>",       # ✅ Blueprint endpoint
            "/api/certificate/verify/<share_code>",  # ✅ Blueprint endpoint
            "/api/certificate/list-all",   # ✅ Blueprint endpoint
            "/api/auth/wallet-login",
            "/api/health"
        ],
        "suggestion": "Check the API documentation for valid endpoints"
    }), 404

@app.errorhandler(500)
def internal_error(e):
    logger.error(f"500 Error: {e}")
    return jsonify({
        "error": "Internal Server Error",
        "timestamp": datetime.now().isoformat(),
        "suggestion": "Check server logs for detailed error information",
        "support": "Contact support if this persists"
    }), 500

# ===================================================================
# ✅ APPLICATION STARTUP
# ===================================================================

if __name__ == "__main__":
    print("🚀 Starting OpenLearnX Professional Dashboard Backend v5.0.0")
    print("📊 Features: Comprehensive Analytics, Real-time Data, Blueprint-based Certificate System")
    print(f"🔗 MongoDB URI: {app.config['MONGODB_URI']}")
    print(f"🌐 Web3 Provider: {app.config['WEB3_PROVIDER_URL']}")
    print(f"📄 Contract Address: {app.config['CONTRACT_ADDRESS']}")
    print(f"🔐 JWT Expiration: {os.getenv('JWT_EXPIRATION_HOURS', 168)} hours")
    print(f"📊 Dashboard Cache: {app.config['DASHBOARD_CACHE_TIMEOUT']} seconds")
    
    print(f"\n📋 Service Status:")
    print(f"   - MongoDB: {'✅ Connected' if service_status.get('mongodb') else '❌ Failed'}")
    print(f"   - Web3/Anvil: {'✅ Connected' if service_status.get('web3') else '❌ Failed'}")
    print(f"   - Comprehensive Dashboard: {'✅ Available' if DASHBOARD_AVAILABLE else '❌ Unavailable'}")
    print(f"   - AI Quiz Service: {'✅ Available' if services_status['ai_quiz'] else '❌ Unavailable'}")
    print(f"   - Certificate System: {'✅ Blueprint Available' if CERTIFICATE_BLUEPRINT_AVAILABLE else '❌ Blueprint Missing'}")
    print(f"   - JWT Authentication: ✅ Configured")
    print(f"   - Enhanced Security: ✅ Timeout Protection")
    print(f"   - Blueprints: {len(blueprints_registered)} registered")
    
    if blueprints_failed:
        print(f"   - Failed blueprints: {len(blueprints_failed)}")
        for prefix, error in blueprints_failed:
            print(f"     ❌ {prefix}: {error}")
    
    print(f"\n🎯 Professional Dashboard Endpoints:")
    print(f"   - GET  /api/dashboard/comprehensive-stats")
    print(f"   - GET  /api/health")
    
    if CERTIFICATE_BLUEPRINT_AVAILABLE:
        print(f"\n🏆 Certificate System Endpoints (Blueprint-based):")
        print(f"   - GET  /api/certificate/test-db")
        print(f"   - POST /api/certificate/mint")
        print(f"   - GET  /api/certificate/test-generation")
        print(f"   - GET  /api/certificate/<certificate_id>")
        print(f"   - GET  /api/certificate/verify/<share_code>")
        print(f"   - GET  /api/certificate/list-all")
    else:
        print(f"\n❌ Certificate System: Blueprint not available")
        print(f"   - Create routes/certificate.py with the blueprint code")
    
    print(f"\n🔐 Authentication Endpoints:")
    print(f"   - POST /api/auth/wallet-login")
    
    print(f"\n🎓 BLUEPRINT-BASED CERTIFICATE SYSTEM:")
    print(f"   ✅ Isolated MongoDB connections (no async conflicts)")
    print(f"   ✅ Unique certificate ID generation")
    print(f"   ✅ Proper student name display")
    print(f"   ✅ Guaranteed database saving")
    print(f"   ✅ Enhanced error handling")
    print(f"   ✅ No event loop conflicts")
    
    # Set MongoDB URI as environment variable
    os.environ['MONGODB_URI'] = app.config['MONGODB_URI']
    
    try:
        app.run(
            host=app.config['HOST'],
            port=app.config['PORT'],
            debug=os.getenv('FLASK_ENV') == 'development',
            threaded=True,
            use_reloader=False  # ✅ Prevent double initialization in debug mode
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Server startup failed: {e}")
        import traceback
        traceback.print_exc()
