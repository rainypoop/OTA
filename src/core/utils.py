from typing import Type

import phonenumbers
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


def convert_to_national_number(value):
    try:
        return str(phonenumbers.parse(value, 'PH').national_number)
    except phonenumbers.NumberParseException:
        text = f"The `{value}` is not a valid phone number"
        raise ValueError(text)