from fastapi import APIRouter, Depends

from src.api.dependencies.requires_api_key import get_api_key
from src.api.schema.ping import Ping
from src.config.config import get_settings
from src.core.exceptions import InvalidAPIKey
from src.core.utils import get_api_error_docs

ping_router = APIRouter(tags=['Ping'])


@ping_router.get(
    '/ping',
    response_model=Ping,
    dependencies=[Depends(get_api_key)],
    responses={
        **get_api_error_docs(InvalidAPIKey)
    }
)
def ping():
    return get_settings().api_metadata
