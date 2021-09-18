from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from starlette.requests import Request

from src.api.controllers.message import get_oldest_to_send_message, \
    confirm_sent
from src.api.dependencies.database_session import get_db
from src.api.dependencies.require_roles import RoleChecker
from src.api.dependencies.requires_access_token import requires_access_token
from src.api.models.role import Role
from src.api.schema.auth import TokenData
from src.api.schema.message import MessageAcknowledge, MessageToSend
from src.core.exceptions import InvalidRole, MessageNotFound, NothingToSend, MessageConfirmationError, \
    MessagePhoneNumberNotFound
from src.core.logger import info
from src.core.utils import get_api_error_docs

message_texter_router = APIRouter(tags=['Message Texter'])


@message_texter_router.get(
    '/to_send',
    response_model=MessageToSend,
    dependencies=[Depends(RoleChecker(Role.TEXTER))],
    responses={
        **get_api_error_docs(MessageNotFound),
        **get_api_error_docs(InvalidRole),
        NothingToSend.status_code: {'description': NothingToSend.__name__}
    }
)
def get_to_send(session: Session = Depends(get_db), tokendata: TokenData = Depends(requires_access_token)):
    status = get_oldest_to_send_message(session, tokendata.sub)
    return MessageToSend.from_orm(status)


@message_texter_router.post(
    '/acknowledge',
    response_model=MessageAcknowledge,
    dependencies=[Depends(RoleChecker(Role.TEXTER))],
    responses={
        **get_api_error_docs(MessageConfirmationError),
        **get_api_error_docs(MessagePhoneNumberNotFound),
    }
)
def post_acknowledge(request: Request, ack: MessageAcknowledge, session: Session = Depends(get_db),
                     tokendata: TokenData = Depends(requires_access_token)):
    info(request, f'Confirming message sent to {ack.phone_number} for event id {ack.event_id} .')
    confirm_sent(session, ack.event_id, tokendata.sub, ack.phone_number, ack.is_success)

    return ack
