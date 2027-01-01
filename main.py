import logging
import os
import time
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, FileResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from database import init_db
from routers import router

BASE_DIR = Path(__file__).resolve().parent

logger = logging.getLogger("todo_app")
logger.setLevel(logging.INFO)
formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")

stream_handler = logging.StreamHandler()
stream_handler.setFormatter(formatter)
logger.addHandler(stream_handler)

file_handler = logging.FileHandler(BASE_DIR / "app.log", encoding="utf-8")
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

app = FastAPI(title="个人待办事项管理系统", version=os.getenv("APP_VERSION", "1.0.0"))

init_db()


@app.middleware("http")
async def log_request(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    cost = round((time.time() - start) * 1000, 2)
    logger.info(
        f"{request.method} {request.url.path} 状态码={response.status_code} 耗时={cost}ms"
    )
    return response


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"message": "请求失败", "data": str(exc.detail)}
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"message": "参数校验失败", "data": str(exc.errors())}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"服务器异常: {exc}")
    return JSONResponse(
        status_code=500,
        content={"message": "服务器内部错误", "data": "请稍后重试"}
    )


app.include_router(router)


@app.get("/")
def index():
    return FileResponse(BASE_DIR / "static" / "index.html")