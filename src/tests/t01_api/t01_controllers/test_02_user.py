from datetime import datetime

import pytest

from src.api.controllers.user import create_user, get_user_by_id, get_user_by_username, delete_user_by_id
from src.core.exceptions import UsernameTakenError, UserNotRegisteredError, UserDeletedError


@pytest.mark.asyncio
async def test_create_user_new():
    await create_user('new_user', 'password', 'admin')


@pytest.mark.asyncio
async def test_user_user_existing():
    with pytest.raises(UsernameTakenError):
        await create_user('new_user', 'password', 'admin')


@pytest.mark.asyncio
async def test_get_existing_user_by_id():
    admin = await get_user_by_id(1)
    assert admin is not None
    assert admin.username == 'admin'
    assert admin.id == 1


@pytest.mark.asyncio
async def test_get_missing_user_by_id():
    with pytest.raises(UserNotRegisteredError):
        await get_user_by_id(999)


@pytest.mark.asyncio
async def test_get_existing_user_by_username():
    admin = await get_user_by_username('admin')
    assert admin is not None
    assert admin.username == 'admin'
    assert admin.id == 1


@pytest.mark.asyncio
async def test_get_missing_user_by_username():
    with pytest.raises(UserNotRegisteredError):
        await get_user_by_username('not existing')


@pytest.mark.asyncio
async def test_get_deleted_user_by_id():
    with pytest.raises(UserDeletedError):
        await delete_user_by_id(4)
        await get_user_by_id(4)


@pytest.mark.asyncio
async def test_get_deleted_user_by_username():
    with pytest.raises(UserDeletedError):
        await get_user_by_username('user3')
