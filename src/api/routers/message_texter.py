from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.api.controllers.message import get_oldest_to_send_message, \
    get_phone_numbers_by_event_id, confirm_sent
from src.api.dependencies.database_session import get_db
from src.api.dependencies.require_roles import RoleChecker
from src.api.dependencies.requires_access_token import requires_access_token
from src.api.models.role import Role
from src.api.schema.auth import TokenData
from src.api.schema.message import MessageSchema, MessageAcknowledge
from src.core.exceptions import InvalidRole, MessageNotFound, NothingToSend, MessageConfirmationError, \
    MessagePhoneNumberNotFound
from src.core.utils import get_api_error_docs

message_texter_router = APIRouter(tags=['Message Texter'])


@message_texter_router.get(
    '/to_send',
    response_model=MessageSchema,
    dependencies=[Depends(RoleChecker(Role.TEXTER))],
    responses={
        **get_api_error_docs(MessageNotFound),
        **get_api_error_docs(InvalidRole),
        NothingToSend.status_code: {'description': NothingToSend.__name__}
    }
)
def get_to_send(session: Session = Depends(get_db), tokendata: TokenData = Depends(requires_access_token)):
    status = get_oldest_to_send_message(session, tokendata.sub)
    phone_numbers = [i.phone_number for i in get_phone_numbers_by_event_id(session, status.event_id)]

    return MessageSchema(
        event_id=status.event_id,
        message=status.message,
        phone_numbers=phone_numbers
    )


@message_texter_router.post(
    '/acknowledge',
    response_model=MessageAcknowledge,
    dependencies=[Depends(RoleChecker(Role.TEXTER))],
    responses={
        **get_api_error_docs(MessageConfirmationError),
        **get_api_error_docs(MessagePhoneNumberNotFound),
    }
)
def post_acknowledge(ack: MessageAcknowledge, session: Session = Depends(get_db),
                     tokendata: TokenData = Depends(requires_access_token)):
    confirm_sent(session, ack.event_id, tokendata.sub, ack.phone_numbers)

    return ack
