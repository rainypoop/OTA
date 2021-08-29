from typing import List, Union

from sqlalchemy.exc import IntegrityError, DataError
from sqlalchemy.orm import Session
from sqlalchemy.orm.exc import StaleDataError

from src.api.models import *
from src.api.models.message import Message
from src.api.models.message_phone_num import MessagePhoneNumber
from src.core.exceptions import MessageIDConflict, MessageOwnershipError, MessageNotFound, MessageAlreadyConfirmed, \
    MessageConfirmationError, MessagePhoneNumberInvalid, NothingToSend, MessagePhoneNumberNotFound


def create_message(session: Session, event_id: int, message: str, phone_numbers: List[str], sender_id: int) -> Message:
    try:
        msg = Message(event_id=event_id, message=message, sender_id=sender_id)

        event_phones = [
            {'event_id': event_id, 'phone_number': int(p)} for p in phone_numbers
        ]

        session.add(msg)
        session.commit()

        session.bulk_insert_mappings(MessagePhoneNumber, event_phones)

        session.commit()

        return msg
    except IntegrityError:
        session.rollback()
        raise MessageIDConflict
    except DataError:
        session.rollback()
        raise MessagePhoneNumberInvalid


def get_phone_numbers_by_event_id(session: Session, event_id: int) -> List[MessagePhoneNumber]:
    return session.query(MessagePhoneNumber).filter(MessagePhoneNumber.event_id == event_id).all()


def get_sent_status_by_event_id_phone_number(session: Session, event_id: int, phone_number: int) -> MessagePhoneNumber:
    msg: MessagePhoneNumber = session.query(MessagePhoneNumber). \
        filter(MessagePhoneNumber.event_id == event_id). \
        filter(MessagePhoneNumber.phone_number == phone_number). \
        first()

    if msg is None:
        raise MessageNotFound

    return msg


def get_sent_phone_numbers_by_event_id(session: Session, event_id: int) -> List[MessagePhoneNumber]:
    sent: MessagePhoneNumber = session.query(MessagePhoneNumber). \
        filter(MessagePhoneNumber.event_id == event_id). \
        filter(MessagePhoneNumber.is_sent == True). \
        all()

    return sent


def get_unsent_phone_numbers_by_event_id(session: Session, event_id: int) -> List[MessagePhoneNumber]:
    sent: MessagePhoneNumber = session.query(MessagePhoneNumber). \
        filter(MessagePhoneNumber.event_id == event_id). \
        filter(MessagePhoneNumber.is_sent == False). \
        all()

    return sent


def get_oldest_to_send_message(session: Session, texter_id: int) -> Message:
    try:
        get_query = session.query(Message). \
            filter(((Message.texter_id == texter_id) & (Message.is_finished == False)) | (Message.texter_id == None))

        message = get_query.first()

        if message is not None:
            message.texter_id = texter_id
            session.commit()
            return get_query.first()

        raise NothingToSend
    except IntegrityError:
        session.rollback()
        raise MessageOwnershipError


def confirm_sent(session: Session, event_id: int, texter_id: int, phone_numbers: List[int]) -> Message:
    try:
        message = session.query(Message). \
            filter(Message.event_id == event_id). \
            filter(Message.texter_id == texter_id). \
            first()

        if message is not None:
            if not message.is_finished:
                message.is_finished = True

                update = [
                    {'event_id': event_id, 'phone_number': p, 'is_sent': True} for p in phone_numbers
                ]
                session.bulk_update_mappings(MessagePhoneNumber, update)

                session.commit()
                return message
            else:
                raise MessageAlreadyConfirmed

        raise MessageNotFound
    except IntegrityError:
        session.rollback()
        raise MessageConfirmationError
    except StaleDataError:
        session.rollback()
        raise MessagePhoneNumberNotFound
