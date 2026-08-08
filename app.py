from pathlib import Path
import sqlite3

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "notes.db"


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


init_db()


@app.get("/")
def index():
    return render_template("index.html")


@app.route("/api/notes", methods=["GET", "POST"])
def notes_api():
    if request.method == "GET":
        with get_db_connection() as conn:
            notes = conn.execute(
                "SELECT id, title, content, created_at FROM notes ORDER BY id DESC"
            ).fetchall()
        return jsonify([dict(note) for note in notes])

    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    content = (data.get("content") or "").strip()

    if not title or not content:
        return jsonify({"error": "Title and content are required."}), 400

    with get_db_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO notes (title, content) VALUES (?, ?)",
            (title, content),
        )
        conn.commit()
        new_note = conn.execute(
            "SELECT id, title, content, created_at FROM notes WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

    return jsonify(dict(new_note)), 201


if __name__ == "__main__":
    app.run(debug=True)
