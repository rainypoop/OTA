from datetime import datetime

import pytest

from src.api.controllers.auth import authenticate_user, create_access_token, decode_access_token
from src.api.controllers.user import create_user, get_user_by_username, delete_user_by_id
from src.api.schema.auth import TokenData
from src.core.exceptions import UserNotRegisteredError, InvalidUserCredentials, UserDeletedError, InvalidToken


@pytest.mark.asyncio
async def test_authenticate_user_admin():
    admin = await authenticate_user('admin', '123456')
    assert admin is not None
    assert admin.role_id == 1


@pytest.mark.asyncio
async def test_authenticate_user_texter():
    texter = await authenticate_user('user1', '123456')
    assert texter is not None
    assert texter.role_id == 2


@pytest.mark.asyncio
async def test_authenticate_user_not_exists():
    with pytest.raises(UserNotRegisteredError):
        await authenticate_user('missing', '123456')


@pytest.mark.asyncio
async def test_authenticate_user_wrong_password():
    with pytest.raises(InvalidUserCredentials):
        await authenticate_user('admin', '1234567')


@pytest.mark.asyncio
async def test_authenticate_user_deleted():
    await create_user('deleted_user_auth_endpoint', '123456', 'texter')
    user = await get_user_by_username('deleted_user_auth_endpoint')
    await delete_user_by_id(user.id)

    with pytest.raises(UserDeletedError):
        await authenticate_user('deleted_user_auth_endpoint', '123456')


@pytest.mark.asyncio
async def test_success_create_access_token():
    admin = await authenticate_user('admin', '123456')
    token = await create_access_token(admin)
    assert token is not None


@pytest.mark.asyncio
async def test_fail_create_access_token():
    with pytest.raises(AttributeError):
        await create_access_token(object)


@pytest.mark.asyncio
async def test_success_decode_create_access_token():
    admin = await authenticate_user('admin', '123456')
    token = await create_access_token(admin)
    decoded = decode_access_token(token)

    assert decoded is not None
    assert type(decoded) == TokenData


@pytest.mark.asyncio
async def test_fail_decode_create_access_token():
    with pytest.raises(InvalidToken):
        decode_access_token("str")
