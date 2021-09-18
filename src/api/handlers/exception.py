from fastapi import Request
from fastapi.responses import JSONResponse

from src.core.exceptions import APIError
from src.core.logger import info
from src.core.utils import APIErrorMessage


def api_error_handler(request: Request, exc: APIError):
    info(request, exc.msg)
    return JSONResponse(
        status_code=exc.status_code,
        content=APIErrorMessage(msg=exc.msg).dict()
    )
