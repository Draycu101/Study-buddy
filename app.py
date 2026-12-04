"""Study Buddy - Flask web server. Run with:  python app.py  then open http://127.0.0.1:5000"""
import os

from flask import Flask, jsonify, render_template, request

import database
from ai_service import AIError, generate_questions


def load_env_file(path=".env"):
    """Tiny .env loader so the API key stays out of the code (no extra package needed)."""
    full = os.path.join(os.path.dirname(os.path.abspath(__file__)), path)
    if not os.path.exists(full):
        return
    with open(full) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env_file()
app = Flask(__name__)
MAX_TITLE_LEN = 120
database.init_db()


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/generate")
def api_generate():
    """User input -> AI processing -> database storage -> result returned to the page."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Request body must be a JSON object."), 400
    title = data.get("title") or ""
    notes = data.get("notes") or ""
    if not isinstance(title, str) or not isinstance(notes, str):
        return jsonify(error="title and notes must be text."), 400
    title = title.strip()[:MAX_TITLE_LEN] or "Untitled notes"
    notes = notes.strip()
    try:
        n = max(1, min(10, int(data.get("num_questions", 5))))
    except (TypeError, ValueError, OverflowError):
        n = 5
    if len(notes) < 50:
        return jsonify(error="Please paste at least a few sentences of notes (50+ characters)."), 400
    if len(notes) > 20000:
        return jsonify(error="Notes are too long. Please keep them under 20,000 characters."), 400
    try:
        questions, source = generate_questions(notes, n)
    except AIError as e:
        return jsonify(error=str(e)), 502
    session_id = database.save_session(title, notes, source, questions)
    return jsonify(database.get_session(session_id))


@app.get("/api/sessions")
def api_sessions():
    return jsonify(database.list_sessions())


@app.get("/api/sessions/<int(max=9223372036854775807):session_id>")
def api_session(session_id):
    s = database.get_session(session_id)
    return jsonify(s) if s else (jsonify(error="Not found"), 404)


@app.delete("/api/sessions/<int(max=9223372036854775807):session_id>")
def api_delete(session_id):
    return jsonify(ok=database.delete_session(session_id))


@app.post("/api/sessions/<int(max=9223372036854775807):session_id>/attempts")
def api_attempt(session_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Request body must be a JSON object."), 400
    s = database.get_session(session_id)
    if not s:
        return jsonify(error="Not found"), 404
    answers = data.get("answers", {})
    if not isinstance(answers, dict):
        return jsonify(error="answers must be an object mapping question id to choice"), 400
    score = sum(1 for q in s["questions"] if str(answers.get(str(q["id"]))) == str(q["answer"]))
    total = len(s["questions"])
    database.save_attempt(session_id, score, total)
    return jsonify(score=score, total=total)


if __name__ == "__main__":
    app.run(debug=True)
