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
            {'event_id': event_id, 'phone_number': p} for p in phone_numbers
        ]

        session.add(msg)
        session.flush()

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


def get_sent_status_by_event_id_phone_number(session: Session, event_id: int, phone_number: str) -> MessagePhoneNumber:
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


def get_oldest_to_send_message(session: Session, texter_id: int) -> MessagePhoneNumber:
    try:
        get_query = session.query(MessagePhoneNumber). \
            filter(((MessagePhoneNumber.is_finished == False) & (MessagePhoneNumber.texter_id == texter_id)) | (
                MessagePhoneNumber.texter_id == None))

        messagePhoneNumber = get_query.first()

        if messagePhoneNumber is not None:
            messagePhoneNumber.texter_id = texter_id
            session.commit()
            return messagePhoneNumber

        raise NothingToSend
    except IntegrityError:
        session.rollback()
        raise MessageOwnershipError


def confirm_sent(session: Session, event_id: int, texter_id: int, phone_number: str,
                 is_sent: bool) -> MessagePhoneNumber:
    try:
        messagePhone = session.query(MessagePhoneNumber). \
            filter(MessagePhoneNumber.event_id == event_id). \
            filter(MessagePhoneNumber.phone_number == phone_number). \
            first()

        if messagePhone is not None:
            if messagePhone.texter_id == texter_id:
                if not messagePhone.is_finished:
                    messagePhone.is_finished = True
                    messagePhone.is_sent = is_sent
                    session.commit()
                    return messagePhone
                else:
                    raise MessageAlreadyConfirmed
            else:
                raise MessageOwnershipError

        raise MessageNotFound
    except IntegrityError:
        session.rollback()
        raise MessageConfirmationError
    except StaleDataError:
        session.rollback()
        raise MessagePhoneNumberNotFound


def is_available_to_send(session: Session, texter_id: int) -> bool:
    oldest = session.query(MessagePhoneNumber). \
        filter(((MessagePhoneNumber.is_finished == False) & (MessagePhoneNumber.texter_id == texter_id)) | (
            MessagePhoneNumber.texter_id == None)). \
        first()

    return oldest is not None


def resend_by_event_id_all(session: Session, event_id: int) -> int:
    try:
        num_updated = session.query(MessagePhoneNumber). \
            filter(MessagePhoneNumber.event_id == event_id). \
            update({MessagePhoneNumber.is_sent: False, MessagePhoneNumber.is_finished: False,
                    MessagePhoneNumber.texter_id: None
                    })
        session.commit()
        return num_updated
    except IntegrityError:
        session.rollback()
        raise MessageConfirmationError


def resend_by_event_id_with_list(session: Session, event_id: int, phone_numbers: List[str]) -> int:
    try:
        num_updated = session.query(MessagePhoneNumber). \
            filter(MessagePhoneNumber.event_id == event_id). \
            filter(MessagePhoneNumber.phone_number.in_(phone_numbers)). \
            update({MessagePhoneNumber.is_sent: False, MessagePhoneNumber.is_finished: False,
                    MessagePhoneNumber.texter_id: None
                    })
        session.commit()
        return num_updated
    except IntegrityError:
        session.rollback()
        raise MessageConfirmationError
