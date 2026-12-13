from datetime import datetime, timezone

from bson import ObjectId
from flask import Blueprint, request, jsonify, current_app
import jwt
from pymongo import MongoClient
from pymongo.errors import PyMongoError

bp = Blueprint("test", __name__)


def get_db():
    # Lazily share a synchronous PyMongo pool for the worker.
    client = current_app.extensions.get("test_mongo")
    if client is None:
        client = MongoClient(current_app.config["MONGODB_URI"], serverSelectionTimeoutMS=5000)
        current_app.extensions["test_mongo"] = client
    return client.get_default_database(default="openlearnx")


def get_user_id():
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    if scheme.lower() != "bearer" or not token:
        return None
    try:
        payload = jwt.decode(token, current_app.config["JWT_SECRET_KEY"], algorithms=["HS256"])
        return payload.get("user_id") or payload.get("sub")
    except jwt.InvalidTokenError:
        return None


def public_question(question):
    return {
        "id": str(question["_id"]),
        "question": question["question"],
        "text": question["question"],
        "options": question["options"],
        "subject": question["subject"],
        "difficulty": question.get("difficulty"),
    }


def correct_index(question):
    correct = question.get("correct_answer")
    options = question["options"]
    if type(correct) is int and 0 <= correct < len(options):
        return correct
    if isinstance(correct, str) and correct in options:
        return options.index(correct)
    return None


@bp.route("/subjects")
def list_subjects():
    try:
        subjects = sorted(subject for subject in get_db().questions.distinct("subject")
                          if isinstance(subject, str) and subject.strip())
        return jsonify({"subjects": subjects})
    except PyMongoError:
        current_app.logger.exception("Could not load practice subjects")
        return jsonify({"error": "Could not load practice subjects"}), 503


@bp.route("/start", methods=["POST"])
def start_test():
    user_id = get_user_id()
    if not user_id:
        return jsonify({"error": "Authentication required"}), 401
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("subject"), str) or not data["subject"].strip():
        return jsonify({"error": "A subject is required"}), 400
    subject = data["subject"].strip()
    try:
        db = get_db()
        candidates = db.questions.find({"subject": subject, "options": {"$type": "array"}}).limit(50)
        questions = [question for question in candidates
                     if isinstance(question.get("question"), str) and correct_index(question) is not None][:10]
        if not questions:
            return jsonify({"error": "No questions available for this subject"}), 404
        session_id = db.test_sessions.insert_one({
            "user_id": user_id,
            "subject": subject,
            "questions": [question["_id"] for question in questions],
            "answers": [],
            "current_question": 0,
            "created_at": datetime.now(timezone.utc),
        }).inserted_id
        return jsonify({
            "session_id": str(session_id), "question": public_question(questions[0]),
            "question_number": 1, "total_questions": len(questions),
        })
    except PyMongoError:
        current_app.logger.exception("Could not start practice test")
        return jsonify({"error": "Could not start test"}), 503


@bp.route("/answer", methods=["POST"])
def submit_answer():
    user_id = get_user_id()
    if not user_id:
        return jsonify({"error": "Authentication required"}), 401
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("session_id"), str):
        return jsonify({"error": "A session is required"}), 400
    if not ObjectId.is_valid(data["session_id"]) or type(data.get("answer")) is not int:
        return jsonify({"error": "Invalid session or answer"}), 400
    try:
        db = get_db()
        lookup = {"_id": ObjectId(data["session_id"]), "user_id": user_id}
        session = db.test_sessions.find_one(lookup)
        if not session:
            return jsonify({"error": "Test session not found"}), 404
        position = session["current_question"]
        question_ids = session["questions"]
        if position >= len(question_ids) or str(question_ids[position]) != data.get("question_id"):
            return jsonify({"error": "Question is no longer active"}), 409

        question = db.questions.find_one({"_id": question_ids[position]})
        answer = data["answer"]
        if not question or not 0 <= answer < len(question["options"]):
            return jsonify({"error": "Invalid question or answer"}), 400
        index = correct_index(question)
        if index is None:
            return jsonify({"error": "Question answer is unavailable"}), 409
        next_position = position + 1
        completed = next_position == len(question_ids)
        next_question = None if completed else db.questions.find_one({"_id": question_ids[next_position]})
        if not completed and next_question is None:
            return jsonify({"error": "Next question is unavailable"}), 409
        correct = answer == index
        result = db.test_sessions.update_one(
            {**lookup, "current_question": position},
            {"$inc": {"current_question": 1}, "$push": {"answers": {"answer": answer, "correct": correct}}},
        )
        if not result.modified_count:
            return jsonify({"error": "Question was already answered"}), 409
        correct_count = sum(item["correct"] for item in session["answers"]) + correct
        return jsonify({
            "feedback": {
                "correct": correct,
                "explanation": question.get("explanation", ""),
                "correct_answer": question["options"][index],
                "current_score": round(100 * correct_count / next_position, 2),
                "total_answered": next_position,
            },
            "test_completed": completed,
            "next_question": public_question(next_question) if next_question else None,
        })
    except PyMongoError:
        current_app.logger.exception("Could not record practice answer")
        return jsonify({"error": "Could not record answer"}), 503
