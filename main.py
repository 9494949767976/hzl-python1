import sqlite3
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI()
DB_FILE = "todo.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done INTEGER DEFAULT 0
        )
    """)
    cursor.execute("SELECT COUNT(*) FROM todos")
    count = cursor.fetchone()[0]
    if count == 0:
        cursor.execute("INSERT INTO todos (title, done) VALUES (?, ?)", ("学习Python", 0))
        cursor.execute("INSERT INTO todos (title, done) VALUES (?, ?)", ("做第一个项目", 0))
    conn.commit()
    conn.close()

init_db()

class TodoCreate(BaseModel):
    title: str

# 1. 网页首页（前端界面）
@app.get("/", response_class=HTMLResponse)
def index():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>我的待办清单</title>
        <style>
            body { font-family: Arial; background: #f4f6f8; padding: 30px; }
            .box { max-width: 500px; margin: auto; background: white; padding: 25px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            h1 { text-align: center; }
            .input-row { display: flex; gap: 10px; margin-bottom: 20px; }
            input { flex: 1; padding: 10px; font-size: 16px; }
            button { padding: 8px 12px; cursor: pointer; border: none; border-radius: 5px; }
            .add-btn { background: #007bff; color: white; }
            li { display: flex; justify-content: space-between; align-items: center; padding: 10px; border-bottom: 1px solid #eee; }
            .done { text-decoration: line-through; color: gray; }
            .btn-done { background: #28a745; color: white; margin-right: 5px; }
            .btn-del { background: #dc3545; color: white; }
        </style>
    </head>
    <body>
        <div class="box">
            <h1>我的待办清单</h1>
            <div class="input-row">
                <input id="taskInput" placeholder="输入新任务..." />
                <button class="add-btn" onclick="addTodo()">添加</button>
            </div>
            <ul id="todoList"></ul>
        </div>
        <script>
            async function loadTodos() {
                const res = await fetch('/todos');
                const data = await res.json();
                const list = document.getElementById('todoList');
                list.innerHTML = '';
                data.data.forEach(t => {
                    const li = document.createElement('li');
                    li.innerHTML = `
                        <span class="${t.done ? 'done' : ''}">#${t.id} ${t.title}</span>
                        <div>
                            ${!t.done ? `<button class="btn-done" onclick="finishTodo(${t.id})">完成</button>` : ''}
                            <button class="btn-del" onclick="deleteTodo(${t.id})">删除</button>
                        </div>
                    `;
                    list.appendChild(li);
                });
            }

            async function addTodo() {
                const input = document.getElementById('taskInput');
                const title = input.value.trim();
                if (!title) return;
                await fetch('/todos', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ title })
                });
                input.value = '';
                loadTodos();
            }

            async function finishTodo(id) {
                await fetch(`/todos/${id}/done`, { method: 'PUT' });
                loadTodos();
            }

            async function deleteTodo(id) {
                await fetch(`/todos/${id}`, { method: 'DELETE' });
                loadTodos();
            }

            loadTodos();
        </script>
    </body>
    </html>
    """
    return html

# 2. 查询所有任务
@app.get("/todos")
def get_todos():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, done FROM todos")
    rows = cursor.fetchall()
    conn.close()
    data = [{"id": r[0], "title": r[1], "done": bool(r[2])} for r in rows]
    return {"message": "成功", "data": data}

# 3. 新增任务
@app.post("/todos")
def create_todo(todo: TodoCreate):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO todos (title, done) VALUES (?, ?)", (todo.title, 0))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"message": "新增成功", "data": {"id": new_id, "title": todo.title, "done": False}}

# 4. 完成任务
@app.put("/todos/{todo_id}/done")
def finish_todo(todo_id: int):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE todos SET done = 1 WHERE id = ?", (todo_id,))
    conn.commit()
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="没找到这个编号的任务")
    cursor.execute("SELECT id, title, done FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    conn.close()
    return {"message": "任务已完成", "data": {"id": row[0], "title": row[1], "done": bool(row[2])}}

# 5. 删除任务
@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, done FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="没找到这个编号的任务")
    cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()
    return {"message": "删除成功", "data": {"id": row[0], "title": row[1], "done": bool(row[2])}}