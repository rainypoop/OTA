import json

from fastapi import APIRouter
from pydantic import ValidationError
from starlette.websockets import WebSocket, WebSocketDisconnect
from websockets.exceptions import ConnectionClosedOK

from src.api.controllers.auth import decode_access_token
from src.api.controllers.message import confirm_sent, get_oldest_to_send_message, is_available_to_send
from src.api.dependencies.database_session import get_db
from src.api.dependencies.websocket_manager import websocket_manager, CODE_EXPIRED_TOKEN, CODE_INVALID_TOKEN, \
    CODE_DUPLICATE_CONNECTION, CONNECTION_TEST
from src.api.schema.message import MessageToSend, MessageAcknowledge
from src.core.exceptions import InvalidToken, ExpiredToken, APIError

message_websocket_router = APIRouter(tags=['Message Texter'])


@message_websocket_router.websocket(
    '/ws',
    'websocket_to_send_and_ack'
)
async def to_send(websocket: WebSocket, token: str = None):
    token_data = None
    try:
        if not token:
            await websocket.accept()
            raise InvalidToken

        token_data = decode_access_token(token)
        await websocket_manager.connect(websocket, token_data.sub)

        while True:
            session = next(get_db())
            token_data = decode_access_token(token)
            if is_available_to_send(session, token_data.sub):
                try:
                    oldest = get_oldest_to_send_message(session, token_data.sub)
                    json_string = str(MessageToSend.from_orm(oldest).json())
                    await websocket_manager.notify_client_by_id(token_data.sub, json_string)

                    receive_json = await websocket.receive_json()
                    resp = MessageAcknowledge(**receive_json)

                    confirm_sent(session, resp.event_id, token_data.sub, resp.phone_number, resp.is_success)
                except APIError as e:
                    print(e)
                except ValidationError as e:
                    print(e)
            else:
                await websocket_manager.get_notif(token_data.sub)
                await websocket_manager.notify_client_by_id(token_data.sub, CONNECTION_TEST)
    except ConnectionClosedOK:
        await websocket.close()
        print('Client has disconnected')
    except WebSocketDisconnect:
        await websocket.close()
        print('Client has disconnected')
    except InvalidToken:
        await websocket.close(CODE_INVALID_TOKEN)
        print('Token is invalid')
    except ExpiredToken:
        await websocket.close(CODE_EXPIRED_TOKEN)
        print('Token is expired')
    finally:
        if token_data is not None:
            websocket_manager.disconnect(token_data.sub)
        print('done')
