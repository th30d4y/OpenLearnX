from datetime import datetime
import logging

from flask import Blueprint, current_app, jsonify, request
import jwt
from utils.database import get_database

from services.real_compiler_service import real_compiler_service

logger = logging.getLogger(__name__)

from utils.rate_limit import rate_limit
bp = Blueprint("compiler", __name__)

db = get_database()


def _json_response(payload, status=200):
    response = jsonify(payload)
    return response, status


def _client_ip():
    forwarded_for = request.headers.get("X-Forwarded-For", "")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.remote_addr or "unknown"


def _log_security(event_type, action, severity="info", status_code=200, metadata=None):
    try:
        log_doc = {
            "timestamp": datetime.utcnow(),
            "event_type": event_type,
            "action": action,
            "status_code": int(status_code),
            "severity": severity,
            "path": request.path,
            "method": request.method,
            "ip": _client_ip(),
            "user_agent": request.headers.get("User-Agent", ""),
            "metadata": metadata or {},
            "metadata_text": str(metadata or {}),
        }
        db.security_logs.insert_one(log_doc)
    except Exception as e:
        print(f"Compiler security log failure: {e}")


def _can_execute(data, allow_exam=False):
    scheme, _, bearer = request.headers.get("Authorization", "").partition(" ")
    if scheme.lower() == "bearer" and bearer:
        try:
            payload = jwt.decode(bearer, current_app.config["JWT_SECRET_KEY"], algorithms=["HS256"])
            if payload.get("user_id") or payload.get("sub"):
                return True
        except jwt.InvalidTokenError:
            return False
    if not allow_exam:
        return False
    exam_code = data.get("exam_code")
    session_id = data.get("session_id")
    if not isinstance(exam_code, str) or not isinstance(session_id, str) or not session_id:
        return False
    exam = db.exams.find_one({
        "exam_code": exam_code.upper(),
        "status": "active",
        "participants.session_id": session_id,
    }, {"end_time": 1})
    return exam is not None and (not exam.get("end_time") or datetime.now() <= exam["end_time"])


@bp.route("/execute", methods=["POST", "OPTIONS"])
@rate_limit(20, 60, "compiler-execute")
def execute_code():
    if request.method == "OPTIONS":
        return _json_response({"status": "ok"}, 200)

    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return _json_response({"success": False, "error": "Expected a JSON object"}, 400)
        if not _can_execute(data, allow_exam=True):
            return _json_response({"success": False, "error": "Sign in or join an active exam to run code"}, 401)
        language = str(data.get("language", "python")).strip().lower()
        code = str(data.get("code", ""))
        input_data = str(data.get("input", ""))

        if not code.strip():
            _log_security(
                "compiler_input_invalid",
                "empty_code_submission",
                severity="warning",
                status_code=400,
                metadata={"language": language},
            )
            return _json_response({"success": False, "error": "No code provided"}, 400)

        result = real_compiler_service.execute_code(code=code, language=language, input_data=input_data)

        log_metadata = {
            "language": language,
            "code_size": len(code),
            "execution_id": result.get("execution_id"),
            "exit_code": result.get("exit_code"),
            "execution_time": result.get("execution_time", 0),
            "memory_used": result.get("memory_used", 0),
            "blocked": bool(result.get("blocked")),
            "security_violations": result.get("security_violations", []),
            "error": result.get("error", ""),
        }

        try:
            status = "success"
            if result.get("blocked"):
                status = "blocked"
            elif result.get("error") and not result.get("success", False):
                status = "failed"

            request_payload = {
                "language": language,
                "code": code[:4000],
                "code_size": len(code),
                "input": input_data[:2000],
                "input_size": len(input_data),
            }
            response_payload = {
                "success": bool(result.get("success")),
                "blocked": bool(result.get("blocked")),
                "execution_id": result.get("execution_id"),
                "output": (result.get("output") or "")[:4000],
                "error": result.get("error", ""),
                "security_violations": result.get("security_violations", []),
                "execution_time": result.get("execution_time", 0),
                "memory_used": result.get("memory_used", 0),
                "exit_code": result.get("exit_code", 0),
            }

            db.code_execution_events.insert_one(
                {
                    "timestamp": datetime.utcnow(),
                    "event_type": "execution",
                    "source": "compiler",
                    "language": language,
                    "execution_id": result.get("execution_id"),
                    "execution_time": result.get("execution_time", 0),
                    "memory_used": result.get("memory_used", 0),
                    "exit_code": result.get("exit_code", 0),
                    "status": status,
                    "blocked": bool(result.get("blocked")),
                    "security_violations": result.get("security_violations", []),
                    "error": result.get("error", ""),
                    "request_body": request_payload,
                    "response_body": response_payload,
                    "ip": _client_ip(),
                    "user_agent": request.headers.get("User-Agent", ""),
                }
            )
        except Exception:
            logger.exception("Failed to log compiler execution event")

        if result.get("blocked"):
            _log_security(
                "compiler_security_block",
                "static_policy_blocked_submission",
                severity="warning",
                status_code=400,
                metadata=log_metadata,
            )
            return _json_response({"success": False, **result}, 400)

        if result.get("error") and not result.get("success", False):
            _log_security(
                "compiler_execution_failed",
                "secure_container_execution_failed",
                severity="warning",
                status_code=400,
                metadata=log_metadata,
            )
            return _json_response({"success": False, **result}, 400)

        _log_security(
            "compiler_execution_success",
            "secure_container_execution_completed",
            severity="info",
            status_code=200,
            metadata=log_metadata,
        )

        return _json_response(result, 200)

    except Exception as e:
        _log_security(
            "compiler_internal_error",
            "compiler_route_exception",
            severity="error",
            status_code=500,
            metadata={"error": str(e)},
        )
        return _json_response({"success": False, "error": f"Server error: {str(e)}"}, 500)


@bp.route("/languages", methods=["GET", "OPTIONS"])
def get_supported_languages():
    if request.method == "OPTIONS":
        return _json_response({"status": "ok"}, 200)

    try:
        return _json_response({"success": True, "languages": real_compiler_service.get_supported_languages()}, 200)
    except Exception as e:
        return _json_response({"success": False, "error": str(e)}, 500)


@bp.route("/test", methods=["POST", "OPTIONS"])
def compiler_test():
    if request.method == "OPTIONS":
        return _json_response({"status": "ok"}, 200)

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return _json_response({"success": False, "error": "Expected a JSON object"}, 400)
    if not _can_execute(data):
        return _json_response({"success": False, "error": "Sign in to test the compiler"}, 401)
    language = str(data.get("language", "python")).strip().lower()

    smoke_code = {
        "python": 'print("ok")',
        "javascript": 'console.log("ok")',
        "java": "public class Main { public static void main(String[] args){ System.out.println(\"ok\"); } }",
        "c": "#include <stdio.h>\nint main(){ printf(\"ok\\n\"); return 0; }",
        "cpp": "#include <iostream>\nint main(){ std::cout << \"ok\\n\"; return 0; }",
        "go": "package main\nimport \"fmt\"\nfunc main(){ fmt.Println(\"ok\") }",
        "rust": "fn main(){ println!(\"ok\"); }",

        "bash": 'printf "%s\n" ok',
        "ruby": 'puts "ok"',
        "php": '<?php echo "ok";',
        "r": 'print("ok")',
        "julia": 'println("ok")',
        "perl": 'print "ok";',
        "lua": 'print("ok")',
        "swift": 'print("ok")',
        "typescript": 'const output: string = "ok"; console.log(output);',
        "csharp": 'using System; class Program { static void Main() { Console.WriteLine("ok"); } }',
        "groovy": 'println "ok"',
    }

    if language not in smoke_code:
        return _json_response({"success": False, "error": f"Unsupported language: {language}"}, 400)

    result = real_compiler_service.execute_code(smoke_code[language], language, "")
    if result.get("success"):
        return _json_response(result, 200)
    return _json_response({"success": False, **result}, 400)


@bp.route("/health", methods=["GET"])
def compiler_health():
    docker_ok = real_compiler_service._get_docker_client() is not None and real_compiler_service.docker_available
    return _json_response(
        {
            "status": "healthy" if docker_ok else "degraded",
            "timestamp": datetime.utcnow().isoformat(),
            "docker_available": docker_ok,
            "secure_execution_only": True,
            "supported_languages": [l["id"] for l in real_compiler_service.get_supported_languages()],
        },
        200 if docker_ok else 503,
    )
