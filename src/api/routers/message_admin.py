from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from starlette.background import BackgroundTasks
from starlette.requests import Request

from src.api.controllers.message import create_message, get_sent_status_by_event_id_phone_number, \
    resend_by_event_id_all, \
    resend_by_event_id_with_list, get_status_all_by_event_id
from src.api.dependencies.database_session import get_db
from src.api.dependencies.require_roles import RoleChecker
from src.api.dependencies.requires_access_token import requires_access_token
from src.api.dependencies.websocket_manager import websocket_manager
from src.api.models.role import Role
from src.api.schema.auth import TokenData
from src.api.schema.message import MessageSendSchema, MessageStatus, MessageStatusMany, MessageResendDetails, \
    MessageResendRequest
from src.core.exceptions import MessageIDConflict, \
    MessagePhoneNumberInvalid, InvalidRole, MessageNotFound, MessagePhoneNumberNotFound
from src.core.logger import info
from src.core.utils import get_api_error_docs

message_admin_router = APIRouter(tags=['Message Admin'])


@message_admin_router.post(
    '/send',
    status_code=201,
    response_model=MessageSendSchema,
    dependencies=[Depends(RoleChecker(Role.ADMIN))],
    responses={
        **get_api_error_docs(MessageIDConflict),
        **get_api_error_docs(MessagePhoneNumberInvalid),
        **get_api_error_docs(InvalidRole)
    }
)
async def send(request: Request, message: MessageSendSchema, background_tasks: BackgroundTasks,
               tokendata: TokenData = Depends(requires_access_token)
               ):
    info(request, f'Sending message details for event id: {message.event_id}.')
    await create_message(message.event_id, message.message, message.phone_numbers, tokendata.sub)
    background_tasks.add_task(websocket_manager.put_notif)
    return message


@message_admin_router.get(
    '/status/{event_id}/all',
    response_model=MessageStatusMany,
    dependencies=[Depends(RoleChecker(Role.ADMIN))],
    responses={
        **get_api_error_docs(InvalidRole)
    }
)
async def get_all_status(event_id: int):
    return await get_status_all_by_event_id(event_id)


@message_admin_router.get(
    '/status/{event_id}/{phone_number}',
    response_model=MessageStatus,
    dependencies=[Depends(RoleChecker(Role.ADMIN))],
    responses={
        **get_api_error_docs(MessageNotFound),
        **get_api_error_docs(InvalidRole)
    }
)
async def get_status(event_id: int, phone_number: str):
    try:
        phone_number = MessageStatus(event_id=1, message='', phone_number=phone_number, status=False).phone_number
    except:
        raise MessagePhoneNumberInvalid

    return await get_sent_status_by_event_id_phone_number(event_id, phone_number)


@message_admin_router.post(
    '/resend/{event_id}/all',
    response_model=MessageStatusMany,
    dependencies=[Depends(RoleChecker(Role.ADMIN))],
    responses={
        **get_api_error_docs(InvalidRole)
    }
)
async def resend_all(request: Request, event_id: int, background_tasks: BackgroundTasks):
    info(request, f'Resending all messages for event id: {event_id}.')
    await resend_by_event_id_all(event_id)
    background_tasks.add_task(websocket_manager.put_notif)
    return await get_status_all_by_event_id(event_id)


@message_admin_router.post(
    '/resend',
    response_model=MessageStatusMany,
    dependencies=[Depends(RoleChecker(Role.ADMIN))],
    responses={
        **get_api_error_docs(InvalidRole),
        **get_api_error_docs(MessagePhoneNumberNotFound)
    }
)
async def resend(request: Request, phone_list: MessageResendRequest, background_tasks: BackgroundTasks):
    info(request, f'Resending messages for event id: {phone_list.event_id}.')
    await resend_by_event_id_with_list(phone_list.event_id, phone_list.phone_numbers)
    background_tasks.add_task(websocket_manager.put_notif)
    return await get_status_all_by_event_id(phone_list.event_id)
