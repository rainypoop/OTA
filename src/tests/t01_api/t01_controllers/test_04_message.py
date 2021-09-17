import pytest

from src.api.controllers.message import create_message, get_sent_status_by_event_id_phone_number, \
    get_sent_phone_numbers_by_event_id, get_unsent_phone_numbers_by_event_id, get_oldest_to_send_message, confirm_sent, \
    get_phone_numbers_by_event_id, is_available_to_send, resend_by_event_id_all, resend_by_event_id_with_list
from src.core.exceptions import MessageIDConflict, MessageNotFound, MessageOwnershipError, MessageConfirmationError, \
    MessagePhoneNumberInvalid, MessagePhoneNumberNotFound


def test_check_available_to_send_no_entry(db_session):
    assert not is_available_to_send(db_session, 2)


def test_create_message_new_event_id_exisiting_user_id(db_session):
    new_message = create_message(db_session, 1, 'hi1', ['1', '2', '3'], 1)

    assert new_message is not None
    assert new_message.message == 'hi1'
    assert new_message.event_id == 1
    assert new_message.sender_id == 1


def test_check_available_to_send_1_entry(db_session):
    assert is_available_to_send(db_session, 2)


def test_create_message_new_event_id_missing_user_id(db_session):
    with pytest.raises(MessageIDConflict):
        create_message(db_session, 1, 'hi2', ['1', '2', '3'], 999)


def test_create_message_duplicate_event_id(db_session):
    with pytest.raises(MessageIDConflict):
        create_message(db_session, 1, 'hi3', ['1', '2', '3'], 2)


def test_create_message_new_event_id_list_duplicate(db_session):
    with pytest.raises(MessageIDConflict):
        create_message(db_session, 2, 'hi4', ['123', '123', '123'], 2)


def test_create_message_new_event_id_list_valid(db_session):
    new_message = create_message(db_session, 3, 'hi5', ['100', '200', '300'], 1)

    assert new_message is not None
    assert new_message.message == 'hi5'
    assert new_message.event_id == 3
    assert new_message.sender_id == 1


def test_get_sent_status_by_event_id_phone_number_missing_phone_number(db_session):
    with pytest.raises(MessageNotFound):
        get_sent_status_by_event_id_phone_number(db_session, 1, '999')


def test_get_sent_status_by_event_id_phone_number_missing_event_id(db_session):
    with pytest.raises(MessageNotFound):
        get_sent_status_by_event_id_phone_number(db_session, 999, '1')


def test_get_sent_status_by_event_id_phone_number_valid(db_session):
    status = get_sent_status_by_event_id_phone_number(db_session, 1, '1')

    assert status.event_id == 1
    assert status.phone_number == '1'
    assert status.is_sent is False


def test_get_sent_phone_numbers_by_event_id_missing_event_id(db_session):
    sent = get_sent_phone_numbers_by_event_id(db_session, 8)

    assert len(sent) == 0


def test_get_sent_phone_numbers_by_event_id_valid_id_none_sent(db_session):
    sent = get_sent_phone_numbers_by_event_id(db_session, 1)

    assert len(sent) == 0


def test_get_unsent_phone_numbers_by_event_id_valid_id_none_sent(db_session):
    sent = get_unsent_phone_numbers_by_event_id(db_session, 1)

    assert len(sent) == 3
    assert sent[0].phone_number == '1'
    assert sent[1].phone_number == '2'
    assert sent[2].phone_number == '3'


def test_get_oldest_to_send_message_not_existing_user(db_session):
    with pytest.raises(MessageOwnershipError):
        get_oldest_to_send_message(db_session, 888)


def test_get_oldest_to_send_message_existing_user_not_acknowledged(db_session):
    oldest = get_oldest_to_send_message(db_session, 2)

    assert oldest.event_id == 1
    assert oldest.texter_id == 2
    assert oldest.message.message == 'hi1'
    assert oldest.is_sent is False


def test_get_oldest_to_send_message_existing_user_not_acknowledged_repeat(db_session):
    oldest = get_oldest_to_send_message(db_session, 2)

    assert oldest.event_id == 1
    assert oldest.texter_id == 2
    assert oldest.message.message == 'hi1'
    assert oldest.is_sent is False


def test_confirm_sent_non_existing(db_session):
    with pytest.raises(MessageNotFound):
        confirm_sent(db_session, 888, 888, "5555", True)


def test_confirm_sent_event_id_missing(db_session):
    with pytest.raises(MessageNotFound):
        confirm_sent(db_session, 88, 2, "2333", True)


def test_confirm_sent_texter_id_missing(db_session):
    with pytest.raises(MessageNotFound):
        confirm_sent(db_session, 1, 88, "2333", True)


def test_confirm_sent_phone_num_missing(db_session):
    with pytest.raises(MessageNotFound):
        confirm_sent(db_session, 1, 2, '78978', True)


def test_confirm_sent_valid(db_session):
    message = confirm_sent(db_session, 1, 2, '1', True)

    assert message.texter_id == 2
    assert message.message.message == 'hi1'


def test_get_sent_phone_numbers_by_event_id_acknowledged(db_session):
    sent = get_sent_phone_numbers_by_event_id(db_session, 1)

    assert len(sent) == 1
    assert sent[0].phone_number == '1'


def test_get_unsent_phone_numbers_by_event_id_acknowledged(db_session):
    sent = get_unsent_phone_numbers_by_event_id(db_session, 1)

    assert len(sent) == 2
    assert sent[0].phone_number == '2'
    assert sent[1].phone_number == '3'


def test_get_oldest_to_send_message_existing_user_acknowledged(db_session):
    oldest = get_oldest_to_send_message(db_session, 2)

    assert oldest.event_id == 1
    assert oldest.texter_id == 2
    assert oldest.message.message == 'hi1'


def test_get_phone_numbers_by_event_id_valid_event_id(db_session):
    assert len(get_phone_numbers_by_event_id(db_session, 1)) == 3


def test_get_phone_numbers_by_event_id_invalid_event_id(db_session):
    assert len(get_phone_numbers_by_event_id(db_session, 99999)) == 0


def test_confirm_sent_valid_event_1_valid_num(db_session):
    message = confirm_sent(db_session, 1, 2, '2', True)

    assert message.texter_id == 2
    assert message.message.message == 'hi1'
    assert message.is_sent is True


def test_confirm_sent_valid_event_1_invalid_phone_number(db_session):
    with pytest.raises(MessageNotFound):
        message = confirm_sent(db_session, 1, 2, '9', True)


def test_confirm_sent_invalid_no_get_oldest(db_session):
    with pytest.raises(MessageOwnershipError):
        message = confirm_sent(db_session, 1, 2, '3', True)


def test_confirm_sent_consume(db_session):
    get_oldest_to_send_message(db_session, 2)
    message = confirm_sent(db_session, 1, 2, '3', True)

    assert message.is_sent
    assert message.is_finished

    get_oldest_to_send_message(db_session, 2)
    message = confirm_sent(db_session, 3, 2, '100', False)

    assert not message.is_sent
    assert message.is_finished

    get_oldest_to_send_message(db_session, 2)
    message = confirm_sent(db_session, 3, 2, '200', True)

    assert message.is_sent
    assert message.is_finished

    get_oldest_to_send_message(db_session, 2)
    message = confirm_sent(db_session, 3, 2, '300', False)

    assert not message.is_sent
    assert message.is_finished


def test_check_available_to_send_all_acknowledged(db_session):
    assert not is_available_to_send(db_session, 2)


def test_resend_all_existing_event_id(db_session):
    updated = resend_by_event_id_all(db_session, 1)
    sent = get_sent_phone_numbers_by_event_id(db_session, 1)

    assert len(sent) == 0
    assert updated == 3

    for i in range(1, 4):
        get_oldest_to_send_message(db_session, 2)
        confirm_sent(db_session, 1, 2, f'{i}', True)


def test_resend_all_missing_event_id(db_session):
    updated = resend_by_event_id_all(db_session, 99999)

    assert updated == 0


def test_resend_with_list_existing_event_id(db_session):
    updated = resend_by_event_id_with_list(db_session, 1, ['1', '2'])

    sent = get_sent_phone_numbers_by_event_id(db_session, 1)
    unsent = get_unsent_phone_numbers_by_event_id(db_session, 1)

    assert len(sent) == 1
    assert len(unsent) == 2
    assert updated == 2

    assert unsent[0].phone_number == '1'
    assert unsent[1].phone_number == '2'
    assert sent[0].phone_number == '3'

    for i in range(1, 3):
        get_oldest_to_send_message(db_session, 2)
        confirm_sent(db_session, 1, 2, f'{i}', True)
