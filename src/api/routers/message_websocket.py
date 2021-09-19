import asyncio
import json
import uuid

from fastapi import APIRouter
from pydantic import ValidationError
from starlette.websockets import WebSocket, WebSocketDisconnect
from websockets.exceptions import ConnectionClosed

from src.api.controllers.auth import decode_access_token
from src.api.controllers.message import confirm_sent, get_oldest_to_send_message, is_available_to_send
from src.api.dependencies.websocket_manager import websocket_manager, CODE_EXPIRED_TOKEN, CODE_INVALID_TOKEN, \
    CONNECTION_TEST, MESSAGE_SENDING
from src.api.schema.message import MessageToSend, MessageAcknowledge
from src.core.exceptions import InvalidToken, ExpiredToken, APIError
from src.core.logger import info, warning

message_websocket_router = APIRouter(tags=['Message Texter'])


async def heartbeat(client_id: uuid.UUID, interval_seconds: int):
    while True:
        await websocket_manager.notify_client_by_id(client_id, CONNECTION_TEST)
        await asyncio.sleep(interval_seconds)


async def send_message_details(id: uuid.UUID, websocket: WebSocket, token: str):
    while True:
        token_data = decode_access_token(token)

        if await is_available_to_send(token_data.sub):
            try:
                oldest = await get_oldest_to_send_message(token_data.sub)
                json_string = str(MessageToSend(**oldest.dict()).json())
                await websocket_manager.notify_client_by_id(id, json_string)

                text = await websocket.receive_text()
                if text == MESSAGE_SENDING:
                    continue
                else:
                    resp = MessageAcknowledge(**json.loads(text))

                await confirm_sent(resp.event_id, token_data.sub, resp.phone_number, resp.is_success)

            except APIError as e:
                warning(websocket, f'{e.msg}.')
            except ValidationError as e:
                warning(websocket, f'{e}')
            finally:
                await asyncio.sleep(1)
        else:
            await websocket_manager.get_notif(id)



@message_websocket_router.websocket(
    '/ws',
    'websocket_to_send_and_ack'
)
async def to_send(websocket: WebSocket, token: str = None):
    id = uuid.uuid4()
    info(websocket, f'Client {id}: connected.')
    await websocket_manager.connect(websocket, id)
    try:
        if not token:
            raise InvalidToken
        await asyncio.gather(heartbeat(id, 5), send_message_details(id, websocket, token))

    except ConnectionClosed:
        await websocket.close()
        info(websocket, f'Client {id}: disconnected.')
    except WebSocketDisconnect:
        await websocket.close()
        info(websocket, f'Client {id}: disconnected.')
    except InvalidToken:
        await websocket.close(CODE_INVALID_TOKEN)
        warning(websocket, f'Client {id}: Token is invalid.')
    except ExpiredToken:
        await websocket.close(CODE_EXPIRED_TOKEN)
        warning(websocket, f'Client {id}: Token is expired.')
    finally:
        websocket_manager.disconnect(id)
        info(websocket, f'Client {id}: Websocket handling finished.')
