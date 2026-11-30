"""SQLite database layer: creates tables and saves/loads study sessions."""
import json
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "study_buddy.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT NOT NULL,
                notes       TEXT NOT NULL,
                ai_source   TEXT NOT NULL,          -- which model produced the questions
                created_at  TEXT DEFAULT (datetime('now', 'localtime'))
            );
            CREATE TABLE IF NOT EXISTS questions (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id  INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
                question    TEXT NOT NULL,
                choices     TEXT NOT NULL,          -- JSON list of 4 strings
                answer      INTEGER NOT NULL,       -- index 0-3 of the correct choice
                explanation TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS attempts (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id  INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
                score       INTEGER NOT NULL,
                total       INTEGER NOT NULL,
                taken_at    TEXT DEFAULT (datetime('now', 'localtime'))
            );
            """
        )


def save_session(title, notes, ai_source, questions):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO sessions (title, notes, ai_source) VALUES (?, ?, ?)",
            (title, notes, ai_source),
        )
        session_id = cur.lastrowid
        for q in questions:
            conn.execute(
                "INSERT INTO questions (session_id, question, choices, answer, explanation) "
                "VALUES (?, ?, ?, ?, ?)",
                (session_id, q["question"], json.dumps(q["choices"]), q["answer"], q["explanation"]),
            )
    return session_id


def list_sessions():
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT s.id, s.title, s.created_at, s.ai_source,
                   (SELECT COUNT(*) FROM questions q WHERE q.session_id = s.id) AS num_questions,
                   (SELECT COUNT(*) FROM attempts a WHERE a.session_id = s.id) AS num_attempts,
                   (SELECT MAX(a.score * 100 / a.total) FROM attempts a WHERE a.session_id = s.id) AS best_pct
            FROM sessions s ORDER BY s.id DESC
            """
        ).fetchall()
    return [dict(r) for r in rows]


def get_session(session_id):
    with get_conn() as conn:
        s = conn.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()
        if not s:
            return None
        qs = conn.execute(
            "SELECT * FROM questions WHERE session_id = ? ORDER BY id", (session_id,)
        ).fetchall()
        attempts = conn.execute(
            "SELECT score, total, taken_at FROM attempts WHERE session_id = ? ORDER BY id DESC",
            (session_id,),
        ).fetchall()
    session = dict(s)
    session["questions"] = [
        {**dict(q), "choices": json.loads(q["choices"])} for q in qs
    ]
    session["attempts"] = [dict(a) for a in attempts]
    return session


def save_attempt(session_id, score, total):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO attempts (session_id, score, total) VALUES (?, ?, ?)",
            (session_id, score, total),
        )


def delete_session(session_id):
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    return cur.rowcount > 0
