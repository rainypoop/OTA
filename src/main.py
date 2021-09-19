import uvicorn
from fastapi import FastAPI

from src.api.handlers.exception import api_error_handler
from src.api.routers.auth import auth_router
from src.api.routers.message_admin import message_admin_router
from src.api.routers.message_texter import message_texter_router
from src.api.routers.message_websocket import message_websocket_router
from src.api.routers.ping import ping_router
from src.config.config import get_settings
from src.core.exceptions import APIError
from src.core.logger import logger
from src.orm.db_setup import database

settings = get_settings()


def get_app() -> FastAPI:
    app = FastAPI(**settings.api_metadata.dict())

    # Add routers
    app.include_router(auth_router)
    app.include_router(ping_router)
    app.include_router(message_admin_router, prefix='/message')
    app.include_router(message_texter_router, prefix='/message')
    app.include_router(message_websocket_router, prefix='/message')

    # Add exception handlers
    app.add_exception_handler(APIError, api_error_handler)

    @app.on_event('startup')
    async def startup():
        await database.connect()

    @app.on_event('shutdown')
    async def shutdown():
        await database.disconnect()

    return app


if __name__ == '__main__':
    try:
        logger.info('Starting API')
        uvicorn.run(get_app(), host="0.0.0.0", port=settings.port, log_level="info")
    except Exception as e:
        logger.critical(e)
    finally:
        logger.info('API Stopped')
