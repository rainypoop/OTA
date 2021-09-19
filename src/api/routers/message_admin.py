from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from starlette.background import BackgroundTasks
from starlette.requests import Request

from src.api.controllers.message import create_message, get_sent_status_by_event_id_phone_number, \
    get_sent_phone_numbers_by_event_id, get_unsent_phone_numbers_by_event_id, resend_by_event_id_all, \
    resend_by_event_id_with_list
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
               session: Session = Depends(get_db),
               tokendata: TokenData = Depends(requires_access_token)
               ):
    info(request, f'Sending message details for event id: {message.event_id}.')
    create_message(session, message.event_id, message.message, message.phone_numbers, tokendata.sub)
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
def get_all_status(event_id: int, session: Session = Depends(get_db)):
    sent = get_sent_phone_numbers_by_event_id(session, event_id)
    unsent = get_unsent_phone_numbers_by_event_id(session, event_id)

    sent_num = [i.phone_number for i in sent]
    unsent_num = [i.phone_number for i in unsent]

    copy = sent.copy()
    copy.extend(unsent.copy())

    message = copy[0].message.message if copy else ""

    return MessageStatusMany(
        sent=sent_num,
        unsent=unsent_num,
        message=message
    )


@message_admin_router.get(
    '/status/{event_id}/{phone_number}',
    response_model=MessageStatus,
    dependencies=[Depends(RoleChecker(Role.ADMIN))],
    responses={
        **get_api_error_docs(MessageNotFound),
        **get_api_error_docs(InvalidRole)
    }
)
def get_status(event_id: int, phone_number: str, session: Session = Depends(get_db)):
    try:
        phone_number = MessageStatus(event_id=1, message='', phone_number=phone_number, status=False).phone_number
    except:
        raise MessagePhoneNumberInvalid

    status = get_sent_status_by_event_id_phone_number(session, event_id, phone_number)
    return MessageStatus(
        event_id=event_id,
        message=status.message.message,
        phone_number=phone_number,
        status=status.is_sent
    )


@message_admin_router.post(
    '/resend/{event_id}/all',
    response_model=MessageResendDetails,
    dependencies=[Depends(RoleChecker(Role.ADMIN))],
    responses={
        **get_api_error_docs(InvalidRole)
    }
)
def resend_all(request: Request, event_id: int, session: Session = Depends(get_db)):
    info(request, f'Resending all messages for event id: {event_id}.')
    resend_numbers_count = resend_by_event_id_all(session, event_id)
    return MessageResendDetails(event_id=event_id, resend_numbers_count=resend_numbers_count)


@message_admin_router.post(
    '/resend',
    response_model=MessageResendDetails,
    dependencies=[Depends(RoleChecker(Role.ADMIN))],
    responses={
        **get_api_error_docs(InvalidRole),
        **get_api_error_docs(MessagePhoneNumberNotFound)
    }
)
def resend(request: Request, phone_list: MessageResendRequest, session: Session = Depends(get_db)):
    info(request, f'Resending messages for event id: {phone_list.event_id}.')
    resend_numbers_count = resend_by_event_id_with_list(session, phone_list.event_id, phone_list.phone_numbers)
    return MessageResendDetails(event_id=phone_list.event_id, resend_numbers_count=resend_numbers_count)
