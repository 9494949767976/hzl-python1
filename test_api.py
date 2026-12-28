from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_get_todos():
    res = client.get("/todos")
    assert res.status_code == 200
    assert res.json()["message"] == "成功"

def test_create_todo():
    res = client.post("/todos", json={"title": "自动化测试任务"})
    assert res.status_code == 200
    assert res.json()["data"]["title"] == "自动化测试任务"

def test_not_found():
    res = client.delete("/todos/999999")
    assert res.status_code == 404