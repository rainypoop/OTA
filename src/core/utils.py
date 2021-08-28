from typing import Type

from pydantic import BaseModel

from src.core.exceptions import APIError


class APIErrorMessage(BaseModel):
    msg: str


def get_api_error_docs(error: Type[APIError]) -> dict:
    """To be used in FastAPI responses.

    Usage:
        app = FastAPI()

        @app.get('/',
            responses={
                **get_api_error_docs(InvalidUserCredentials),
                **get_api_error_docs(APIError)
            }
    """
    return {
        error.status_code: {
            "model": APIErrorMessage,
            "description": error.__name__
        }
    }
