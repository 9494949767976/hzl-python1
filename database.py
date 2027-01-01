import os
import sqlite3

DB_FILE = os.getenv("TODO_DB_FILE", "todo.db")


def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT DEFAULT '默认',
            priority INTEGER DEFAULT 2,
            due_date TEXT DEFAULT '',
            done INTEGER DEFAULT 0
        )
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_todos_done ON todos(done)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_todos_category ON todos(category)")
    cursor.execute("SELECT COUNT(*) FROM todos")
    count = cursor.fetchone()[0]
    if count == 0:
        cursor.execute(
            "INSERT INTO todos (title, category, priority, due_date, done) VALUES (?, ?, ?, ?, ?)",
            ("学习Python", "学习", 2, "", 0)
        )
        cursor.execute(
            "INSERT INTO todos (title, category, priority, due_date, done) VALUES (?, ?, ?, ?, ?)",
            ("做第一个项目", "项目", 3, "", 0)
        )
    conn.commit()
    conn.close()