import pytest

from src.api.controllers.message import create_message, get_sent_status_by_event_id_phone_number, \
    get_oldest_to_send_message, confirm_sent, is_available_to_send, resend_by_event_id_all, \
    resend_by_event_id_with_list, get_status_many_by_event_id
from src.core.exceptions import MessageIDConflict, MessageNotFound, MessageOwnershipError


@pytest.mark.asyncio
async def test_check_available_to_send_no_entry():
    assert not (await is_available_to_send(2))


@pytest.mark.asyncio
async def test_create_message_new_event_id_exisiting_user_id():
    await create_message(1, 'hi1', ['9000000001', '9000000002', '9000000003'], 1)


@pytest.mark.asyncio
async def test_check_available_to_send_1_entry():
    assert await is_available_to_send(2)


@pytest.mark.asyncio
async def test_create_message_new_event_id_missing_user_id():
    with pytest.raises(MessageIDConflict):
        await create_message(1, 'hi2', ['9000000001', '9000000002', '9000000003'], 999)


@pytest.mark.asyncio
async def test_create_message_duplicate_event_id():
    with pytest.raises(MessageIDConflict):
        await create_message(1, 'hi3', ['9000000001', '9000000002', '9000000003'], 2)


@pytest.mark.asyncio
async def test_create_message_new_event_id_list_valid():
    await create_message(3, 'hi5', ['9000000100', '9000000200', '9000000300'], 1)


@pytest.mark.asyncio
async def test_get_sent_status_by_event_id_phone_number_missing_phone_number():
    with pytest.raises(MessageNotFound):
        await get_sent_status_by_event_id_phone_number(1, '999')


@pytest.mark.asyncio
async def test_get_sent_status_by_event_id_phone_number_missing_event_id():
    with pytest.raises(MessageNotFound):
        await get_sent_status_by_event_id_phone_number(999, '9000000001')


@pytest.mark.asyncio
async def test_get_sent_status_by_event_id_phone_number_valid():
    status = await get_sent_status_by_event_id_phone_number(1, '9000000001')

    assert status.event_id == 1
    assert status.phone_number == '9000000001'
    assert status.is_sent is False


@pytest.mark.asyncio
async def test_get_overall_status_by_event_id():
    status = await get_status_many_by_event_id(1)

    assert len(status.sent) == 0
    assert len(status.unsent) == 3

    assert status.unsent[0] == '9000000001'
    assert status.unsent[1] == '9000000002'
    assert status.unsent[2] == '9000000003'


@pytest.mark.asyncio
async def test_get_oldest_to_send_message_not_existing_user():
    with pytest.raises(MessageOwnershipError):
        await get_oldest_to_send_message(888)


@pytest.mark.asyncio
async def test_get_oldest_to_send_message_existing_user_not_acknowledged():
    oldest = await get_oldest_to_send_message(2)

    assert oldest.event_id == 1
    assert oldest.texter_id == 2
    assert oldest.message == 'hi1'
    assert oldest.is_sent is False


@pytest.mark.asyncio
async def test_get_oldest_to_send_message_existing_user_not_acknowledged_repeat():
    oldest = await get_oldest_to_send_message(2)

    assert oldest.event_id == 1
    assert oldest.texter_id == 2
    assert oldest.message == 'hi1'
    assert oldest.is_sent is False


@pytest.mark.asyncio
async def test_confirm_sent_non_existing():
    with pytest.raises(MessageNotFound):
        await confirm_sent(888, 888, "5555", True)


@pytest.mark.asyncio
async def test_confirm_sent_event_id_missing():
    with pytest.raises(MessageNotFound):
        await confirm_sent(88, 2, "2333", True)


@pytest.mark.asyncio
async def test_confirm_sent_texter_id_missing():
    with pytest.raises(MessageNotFound):
        await confirm_sent(1, 88, "2333", True)


@pytest.mark.asyncio
async def test_confirm_sent_phone_num_missing():
    with pytest.raises(MessageNotFound):
        await confirm_sent(1, 2, '78978', True)


@pytest.mark.asyncio
async def test_confirm_sent_valid():
    message = await confirm_sent(1, 2, '9000000001', True)

    assert message.texter_id == 2
    assert message.message == 'hi1'


@pytest.mark.asyncio
async def test_get_sent_phone_numbers_by_event_id_acknowledged():
    status = await get_status_many_by_event_id(1)

    assert status.message == 'hi1'
    assert len(status.sent) == 1
    assert len(status.unsent) == 2

    assert status.sent[0] == '9000000001'

    assert status.unsent[0] == '9000000002'
    assert status.unsent[1] == '9000000003'


@pytest.mark.asyncio
async def test_get_oldest_to_send_message_existing_user_acknowledged():
    oldest = await get_oldest_to_send_message(2)

    assert oldest.event_id == 1
    assert oldest.texter_id == 2
    assert oldest.message == 'hi1'


@pytest.mark.asyncio
async def test_confirm_sent_valid_event_1_valid_num():
    message = await confirm_sent(1, 2, '9000000002', True)

    assert message.texter_id == 2
    assert message.message == 'hi1'
    assert message.is_sent is True


@pytest.mark.asyncio
async def test_confirm_sent_valid_event_1_invalid_phone_number():
    with pytest.raises(MessageNotFound):
        await confirm_sent(1, 2, '9', True)


@pytest.mark.asyncio
async def test_confirm_sent_invalid_no_get_oldest():
    with pytest.raises(MessageOwnershipError):
        await confirm_sent(1, 2, '9000000003', True)


@pytest.mark.asyncio
async def test_confirm_sent_consume():
    await get_oldest_to_send_message(2)
    message = await confirm_sent(1, 2, '9000000003', True)

    assert message.is_sent
    assert message.is_finished

    await get_oldest_to_send_message(2)
    message = await confirm_sent(3, 2, '9000000100', False)

    assert not message.is_sent
    assert message.is_finished

    await get_oldest_to_send_message(2)
    message = await confirm_sent(3, 2, '9000000200', True)

    assert message.is_sent
    assert message.is_finished

    await get_oldest_to_send_message(2)
    message = await confirm_sent(3, 2, '9000000300', False)

    assert not message.is_sent
    assert message.is_finished


@pytest.mark.asyncio
async def test_check_available_to_send_all_acknowledged():
    assert not (await is_available_to_send(2))


@pytest.mark.asyncio
async def test_resend_all_existing_event_id():
    await resend_by_event_id_all(1)
    status = await get_status_many_by_event_id(1)

    assert len(status.sent) == 0

    for i in range(1, 4):
        await get_oldest_to_send_message(2)
        await confirm_sent(1, 2, f'900000000{i}', True)


@pytest.mark.asyncio
async def test_resend_all_missing_event_id():
    await resend_by_event_id_all(99999)


@pytest.mark.asyncio
async def test_resend_with_list_existing_event_id():
    await resend_by_event_id_with_list(1, ['9000000001', '9000000002'])

    status = await get_status_many_by_event_id(1)

    assert len(status.sent) == 1
    assert len(status.unsent) == 2

    assert status.unsent[0] == '9000000001'
    assert status.unsent[1] == '9000000002'
    assert status.sent[0] == '9000000003'

    for i in range(1, 3):
        await get_oldest_to_send_message(2)
        await confirm_sent(1, 2, f'900000000{i}', True)
