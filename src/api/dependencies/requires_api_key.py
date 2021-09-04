from fastapi import Security
from fastapi.security import APIKeyHeader

from src.config.config import get_settings
from src.core.exceptions import InvalidAPIKey

API_KEY_NAME = 'x-api-key'
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)


async def get_api_key(api_key: str = Security(api_key_header)):
    if api_key == get_settings().secret_key:
        return api_key
    else:
        raise InvalidAPIKey
