from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import uuid
from datetime import date, timedelta

app = Flask(__name__)

DB_FILE = "tasks.db"

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                text TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)

def parse_date(date_str):
    try:
        return date.fromisoformat(date_str)
    except (ValueError, TypeError):
        return date.today()

@app.route("/")
def index():
    selected = parse_date(request.args.get("date"))
    prev_day = (selected - timedelta(days=1)).isoformat()
    next_day = (selected + timedelta(days=1)).isoformat()
    is_today = selected == date.today()

    with get_db() as conn:
        tasks = conn.execute(
            "SELECT * FROM tasks WHERE created_at = ? ORDER BY rowid",
            (selected.isoformat(),)
        ).fetchall()

    return render_template("index.html",
        tasks=tasks,
        selected=selected.isoformat(),
        prev_day=prev_day,
        next_day=next_day,
        is_today=is_today,
        today=date.today().isoformat()
    )

@app.route("/add", methods=["POST"])
def add():
    text = request.form.get("task", "").strip()
    selected = request.form.get("date", date.today().isoformat())
    if text:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO tasks (id, text, done, created_at) VALUES (?, ?, 0, ?)",
                (str(uuid.uuid4()), text, selected)
            )
    return redirect(url_for("index", date=selected))

@app.route("/toggle/<task_id>")
def toggle(task_id):
    selected = request.args.get("date", date.today().isoformat())
    with get_db() as conn:
        conn.execute("UPDATE tasks SET done = 1 - done WHERE id = ?", (task_id,))
    return redirect(url_for("index", date=selected))

@app.route("/delete/<task_id>")
def delete(task_id):
    selected = request.args.get("date", date.today().isoformat())
    with get_db() as conn:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    return redirect(url_for("index", date=selected))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
