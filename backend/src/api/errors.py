from fastapi import Request
from fastapi.responses import JSONResponse

from .response import ApiResponse


class AppError(Exception):
    def __init__(self, code: int, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code


class NotFoundError(AppError):
    def __init__(self, message: str = "资源不存在"):
        super().__init__(code=4002, message=message, status_code=404)


class AnalysisNotReadyError(AppError):
    def __init__(self, message: str = "分析尚未完成"):
        super().__init__(code=4003, message=message, status_code=400)


async def global_exception_handler(request: Request, exc: Exception):
    if isinstance(exc, AppError):
        return JSONResponse(
            status_code=exc.status_code,
            content=ApiResponse(code=exc.code, data=None, message=exc.message).model_dump(),
        )
    return JSONResponse(
        status_code=500,
        content=ApiResponse(code=5001, data=None, message="内部错误").model_dump(),
    )
