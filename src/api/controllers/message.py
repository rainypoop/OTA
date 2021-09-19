from datetime import datetime
from typing import List, Union

from pymysql import IntegrityError
from sqlalchemy import select

from src.api.models import *
from src.api.models.message import Message
from src.api.models.message_phone_num import MessagePhoneNumber
from src.api.schema.message import MessageSummarySchema, MessagePhoneNumberSchema, MessageStatusMany, MessageStatus
from src.core.exceptions import MessageIDConflict, MessageOwnershipError, MessageNotFound, MessageAlreadyConfirmed, \
    MessageConfirmationError, NothingToSend, MessagePhoneNumberNotFound
from src.orm.db_setup import database


async def create_message(event_id: int, message: str, phone_numbers: List[str], sender_id: int):
    try:
        values = {
            Message.message.name: message,
            Message.event_id.name: event_id,
            Message.sender_id.name: sender_id,
            Message.created_at.name: datetime.utcnow(),
            Message.updated_at.name: datetime.utcnow()
        }
        query = Message.__table__.insert(values=values)
        await database.execute(query)

        event_phones = [
            {
                MessagePhoneNumber.event_id.name: event_id,
                MessagePhoneNumber.phone_number.name: p,
                MessagePhoneNumber.is_sent.name: False,
                MessagePhoneNumber.is_finished.name: False
            } for p in set(phone_numbers)
        ]

        query = MessagePhoneNumber.__table__.insert()
        await database.execute_many(query, event_phones)

    except IntegrityError:
        raise MessageIDConflict


async def get_sent_status_by_event_id_phone_number(event_id: int, phone_number: str) -> MessageStatus:
    join = MessagePhoneNumber.__table__.join(Message, MessagePhoneNumber.event_id == Message.event_id)
    query = select([MessagePhoneNumber, Message.message, MessagePhoneNumber.is_sent.label('status')]). \
        filter(MessagePhoneNumber.event_id == event_id). \
        filter(MessagePhoneNumber.phone_number == phone_number). \
        select_from(join)

    msg = await database.fetch_one(query)

    if msg is None:
        raise MessageNotFound

    return MessageStatus(**msg)


async def get_status_all_by_event_id(event_id: int) -> MessageStatusMany:
    query = select([Message.message]).filter(Message.event_id == event_id).select_from(Message.__table__)
    message = await database.fetch_val(query) or ""

    query = MessagePhoneNumber.__table__.select(). \
        filter(MessagePhoneNumber.event_id == event_id). \
        filter(MessagePhoneNumber.is_sent == True)
    sent = [s[MessagePhoneNumber.phone_number.name] async for s in database.iterate(query)]

    query = MessagePhoneNumber.__table__.select(). \
        filter(MessagePhoneNumber.event_id == event_id). \
        filter(MessagePhoneNumber.is_sent == False)
    unsent = [s[MessagePhoneNumber.phone_number.name] async for s in database.iterate(query)]

    return MessageStatusMany(**locals())


async def get_oldest_to_send_message(texter_id: int) -> MessagePhoneNumberSchema:
    try:
        join = MessagePhoneNumber.__table__.join(Message, MessagePhoneNumber.event_id == Message.event_id)
        get_query = select(
            [MessagePhoneNumber, Message.message],
            whereclause=((MessagePhoneNumber.is_finished == False) & (MessagePhoneNumber.texter_id == texter_id)) |
                        (MessagePhoneNumber.texter_id == None)
        ) \
            .select_from(join)

        message_phone_number = await database.fetch_one(query=get_query)

        if message_phone_number is not None:
            message_phone_number = MessagePhoneNumberSchema(**message_phone_number)
            update_query = MessagePhoneNumber.__table__.update(). \
                filter(MessagePhoneNumber.event_id == message_phone_number.event_id). \
                filter(MessagePhoneNumber.phone_number == message_phone_number.phone_number)
            await database.execute(update_query, {MessagePhoneNumber.texter_id.name: texter_id})
            message_phone_number.texter_id = texter_id
            return message_phone_number

        raise NothingToSend
    except IntegrityError:
        raise MessageOwnershipError


async def confirm_sent(event_id: int, texter_id: int, phone_number: str, is_sent: bool) -> MessagePhoneNumberSchema:
    try:
        join = MessagePhoneNumber.__table__.join(Message, Message.event_id, MessagePhoneNumber.event_id)
        get_query = select([MessagePhoneNumber, Message.message]). \
            filter(MessagePhoneNumber.event_id == event_id). \
            filter(MessagePhoneNumber.phone_number == phone_number). \
            select_from(join)

        message_phone = await database.fetch_one(get_query)

        if message_phone is not None:
            message_phone = MessagePhoneNumberSchema(**message_phone)
            if message_phone.texter_id == texter_id:
                if not message_phone.is_finished:
                    update_query = MessagePhoneNumber.__table__.update(). \
                        filter(MessagePhoneNumber.event_id == event_id). \
                        filter(MessagePhoneNumber.phone_number == phone_number). \
                        filter(MessagePhoneNumber.texter_id == texter_id)

                    await database.execute(update_query, {
                        MessagePhoneNumber.is_finished.name: True,
                        MessagePhoneNumber.is_sent.name: is_sent
                    })
                    message_phone.is_finished = True
                    message_phone.is_sent = is_sent
                    return message_phone
                else:
                    raise MessageAlreadyConfirmed
            else:
                raise MessageOwnershipError
        raise MessageNotFound
    except IntegrityError:
        raise MessageConfirmationError


async def is_available_to_send(texter_id: int) -> bool:
    query = MessagePhoneNumber.__table__.select(). \
        filter(((MessagePhoneNumber.is_finished == False) & (MessagePhoneNumber.texter_id == texter_id)) | (
            MessagePhoneNumber.texter_id == None))
    oldest = await database.fetch_one(query)
    return oldest is not None


async def resend_by_event_id_all(event_id: int) -> None:
    try:
        query = MessagePhoneNumber.__table__.update(). \
            filter(MessagePhoneNumber.event_id == event_id)
        await database.execute(query, {
            MessagePhoneNumber.is_sent.name: False,
            MessagePhoneNumber.is_finished.name: False,
            MessagePhoneNumber.texter_id.name: None
        })
    except IntegrityError:
        raise MessageConfirmationError


async def resend_by_event_id_with_list(event_id: int, phone_numbers: List[str]) -> None:
    try:
        query = MessagePhoneNumber.__table__.update(). \
            filter(MessagePhoneNumber.event_id == event_id). \
            filter(MessagePhoneNumber.phone_number.in_(phone_numbers))
        await database.execute(query, {
            MessagePhoneNumber.is_sent.name: False,
            MessagePhoneNumber.is_finished.name: False,
            MessagePhoneNumber.texter_id.name: None
        })
    except IntegrityError:
        raise MessageConfirmationError
