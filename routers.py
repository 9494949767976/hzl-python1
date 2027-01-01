import os
import time
from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from database import get_conn
from schemas import TodoCreate, TodoUpdate

router = APIRouter()


def row_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "category": row["category"],
        "priority": row["priority"],
        "due_date": row["due_date"],
        "done": bool(row["done"])
    }


@router.get("/health")
def health():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT 1")
    cursor.fetchone()
    conn.close()
    return {
        "message": "服务正常",
        "data": {
            "status": "ok",
            "version": os.getenv("APP_VERSION", "1.0.0"),
            "time": int(time.time())
        }
    }


@router.get("/todos")
def get_todos(
    done: Optional[bool] = None,
    keyword: Optional[str] = None,
    category: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100)
):
    conn = get_conn()
    cursor = conn.cursor()
    where = []
    params = []
    if done is not None:
        where.append("done = ?")
        params.append(1 if done else 0)
    if keyword:
        where.append("title LIKE ?")
        params.append(f"%{keyword}%")
    if category:
        where.append("category = ?")
        params.append(category)
    where_sql = (" WHERE " + " AND ".join(where)) if where else ""

    cursor.execute(f"SELECT COUNT(*) AS total FROM todos{where_sql}", params)
    total = cursor.fetchone()["total"]

    offset = (page - 1) * page_size
    sql = f"SELECT * FROM todos{where_sql} ORDER BY priority DESC, id DESC LIMIT ? OFFSET ?"
    cursor.execute(sql, params + [page_size, offset])
    rows = cursor.fetchall()
    conn.close()

    data = [row_to_dict(row) for row in rows]
    return {
        "message": "成功",
        "data": data,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.post("/todos")
def create_todo(todo: TodoCreate):
    if todo.priority not in (1, 2, 3):
        raise HTTPException(status_code=400, detail="优先级只能是1到3")
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO todos (title, category, priority, due_date, done) VALUES (?, ?, ?, ?, ?)",
        (todo.title, todo.category, todo.priority, todo.due_date, 0)
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.execute("SELECT * FROM todos WHERE id = ?", (new_id,))
    row = cursor.fetchone()
    conn.close()
    return {"message": "新增成功", "data": row_to_dict(row)}


@router.put("/todos/{todo_id}")
def update_todo(todo_id: int, todo: TodoUpdate):
    if todo.priority is not None and todo.priority not in (1, 2, 3):
        raise HTTPException(status_code=400, detail="优先级只能是1到3")

    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="没找到这个编号的任务")

    fields = []
    params = []
    if todo.title is not None:
        if not todo.title.strip():
            conn.close()
            raise HTTPException(status_code=400, detail="标题不能为空")
        fields.append("title = ?")
        params.append(todo.title.strip())
    if todo.category is not None:
        fields.append("category = ?")
        params.append(todo.category)
    if todo.priority is not None:
        fields.append("priority = ?")
        params.append(todo.priority)
    if todo.due_date is not None:
        fields.append("due_date = ?")
        params.append(todo.due_date)
    if todo.done is not None:
        fields.append("done = ?")
        params.append(1 if todo.done else 0)

    if not fields:
        conn.close()
        raise HTTPException(status_code=400, detail="没有需要修改的字段")

    params.append(todo_id)
    sql = "UPDATE todos SET " + ", ".join(fields) + " WHERE id = ?"
    cursor.execute(sql, params)
    conn.commit()
    cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    conn.close()
    return {"message": "修改成功", "data": row_to_dict(row)}


@router.put("/todos/{todo_id}/done")
def finish_todo(todo_id: int):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("UPDATE todos SET done = 1 WHERE id = ?", (todo_id,))
    conn.commit()
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="没找到这个编号的任务")
    cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    conn.close()
    return {"message": "任务已完成", "data": row_to_dict(row)}


@router.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="没找到这个编号的任务")
    cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()
    return {"message": "删除成功", "data": row_to_dict(row)}