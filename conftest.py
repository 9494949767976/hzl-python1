import os
import pytest
from fastapi.testclient import TestClient

# 关键：在导入 main 之前设置环境变量，让应用使用测试数据库
os.environ["TODO_DB_FILE"] = "test_todo.db"

from main import app

@pytest.fixture(scope="function")
def client(tmp_path):
    """
    每个测试函数都使用独立的临时数据库，测试结束后自动清理。
    tmp_path 是 pytest 提供的临时目录，每个测试都不一样。
    """
    # 在临时目录中创建一个全新的数据库文件
    test_db = tmp_path / "test_todo.db"
    os.environ["TODO_DB_FILE"] = str(test_db)

    # 启动测试客户端，此时 main 中的 init_db() 会在临时目录创建表
    with TestClient(app) as c:
        yield c

    # 测试结束后，TestClient 的 with 块已确保所有连接关闭
    # 此时 tmp_path 目录会被 pytest 自动清理，不会再出现文件占用