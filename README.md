一 项目简介

本项目使用 Python 和 FastAPI 开发，实现待办任务的增删改查、状态标记、分类优先级管理和分页筛选，数据保存到本地 SQLite 数据库，并提供网页操作界面、请求日志和接口自动化测试。



二 项目结构

1 main.py 服务入口，负责日志中间件和统一异常处理

2 database.py 数据库连接、建表和初始化

3 schemas.py 请求参数校验模型

4 routers.py 接口路由和业务逻辑

5 static/index.html 前端操作页面

6 test\_api.py 接口自动化测试

7.conftest.py 测试公共配置，提供独立临时数据库



三 技术栈

1 后端使用 Python FastAPI 和 Pydantic

2 数据库使用 SQLite

3 前端使用 HTML CSS 和 JavaScript

4 测试使用 Pytest 和 TestClient



四 功能列表

1 查询任务，支持状态筛选、关键词搜索、分类筛选和分页

2 新增任务，支持标题、分类、优先级和截止日期

3 修改任务内容和状态

4 标记任务为已完成

5 删除指定任务

6 提供健康检查接口 /health 返回版本状态

7 记录请求日志到 app.log，统一异常返回格式

8 服务重启后数据不丢失



五 启动方式

1 安装依赖，在项目目录执行 pip install fastapi uvicorn pytest httpx

2 启动服务，在项目目录执行 uvicorn main:app --reload

3 浏览器访问网页界面 http://127.0.0.1:8000/

4 浏览器访问接口文档 http://127.0.0.1:8000/docs

5 运行测试执行 pytest -v



六 运行截图

1 网页主界面

images/1\_web.png

2 接口文档

images/2\_docs.png

3 服务启动

images/3\_uvicorn.png

4 测试通过

images/4\_pytest.png

