def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["data"]["status"] == "ok"

def test_get_todos(client):
    res = client.get("/todos")
    assert res.status_code == 200
    assert res.json()["message"] == "成功"

def test_create_update_query(client):
    res = client.post(
        "/todos",
        json={"title": "待修改任务", "category": "测试", "priority": 1}
    )
    assert res.status_code == 200
    todo_id = res.json()["data"]["id"]

    res2 = client.put(
        f"/todos/{todo_id}",
        json={"title": "已修改任务", "priority": 3}
    )
    assert res2.status_code == 200
    assert res2.json()["data"]["title"] == "已修改任务"

    res3 = client.get("/todos", params={"keyword": "已修改任务"})
    assert res3.status_code == 200
    assert res3.json()["total"] >= 1

    client.delete(f"/todos/{todo_id}")

def test_invalid_priority(client):
    res = client.post("/todos", json={"title": "错误优先级", "priority": 9})
    assert res.status_code == 400

def test_not_found(client):
    res = client.delete("/todos/999999")
    assert res.status_code == 404