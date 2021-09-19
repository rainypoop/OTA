import logging

from starlette.requests import Request, HTTPConnection

formatter = logging.Formatter('%(asctime)s %(levelname)-8s %(message)s')

file_handler = logging.FileHandler(f'message_blasting.log')
file_handler.setFormatter(formatter)

logger = logging.getLogger('message_blaster')
logger.setLevel(logging.DEBUG)
logger.addHandler(file_handler)


def format_msg(request: HTTPConnection, msg: str):
    if isinstance(request, Request):
        return f"{request.client.host}:{request.client.port} - {request.method} {request.url} - {msg}"
    else:
        return f"{request.client.host}:{request.client.port} - {request.base_url} - {msg}"


def info(connection: HTTPConnection, msg: str):
    logger.info(format_msg(connection, msg))


def warning(connection: HTTPConnection, msg: str):
    logger.warning(format_msg(connection, msg))


def critical(connection: HTTPConnection, msg: str):
    logger.critical(format_msg(connection, msg))
