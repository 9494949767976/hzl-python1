一 项目简介

本项目使用 Python 和 FastAPI 开发，实现待办任务的增删改查和状态标记，数据保存到本地数据库，并提供简单网页操作界面。



二 技术栈

1 后端使用 Python FastAPI 和 Pydantic

2 数据库使用 SQLite

3 前端使用 HTML CSS 和 JavaScript

4 测试使用 Pytest 和 TestClient



三 功能列表

1 查询全部待办任务

2 新增待办任务

3 标记任务为已完成

4 删除指定任务

5 服务重启后数据不丢失

6 提供基础接口自动化测试



四 启动方式

1 安装依赖，在命令行执行 pip install fastapi uvicorn pytest httpx

2 启动服务，在项目目录执行 uvicorn main:app --reload

3 浏览器访问网页界面 http://127.0.0.1:8000/

4 浏览器访问接口文档 http://127.0.0.1:8000/docs

五 运行截图
1 网页主界面
todo-image/主界面.png
2 接口文档
todo-image/接口.png
3 服务启动
todo-image/终端服务启动.png
4 测试通过
todo-image/测试通过.png
