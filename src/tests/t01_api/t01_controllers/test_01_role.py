import pytest

from src.api.controllers.role import create_role, get_role_by_id, get_role_by_name, delete_role_by_id
from src.core.exceptions import ResourceDuplicateError, ResourceNotFoundError, ResourceDeletedError


@pytest.mark.asyncio
async def test_create_role_new():
    await create_role('new_role')


@pytest.mark.asyncio
async def test_create_role_existing():
    with pytest.raises(ResourceDuplicateError):
        await create_role('new_role')


@pytest.mark.asyncio
async def test_get_existing_role_by_id():
    admin = await get_role_by_id(1)
    assert admin.role is not None
    assert admin.role == 'admin'
    assert admin.id == 1


@pytest.mark.asyncio
async def test_get_missing_role_by_id():
    with pytest.raises(ResourceNotFoundError):
        await get_role_by_id(999)


@pytest.mark.asyncio
async def test_get_existing_role_by_name():
    admin = await get_role_by_name('admin')
    assert admin.role is not None
    assert admin.role == 'admin'
    assert admin.id == 1


@pytest.mark.asyncio
async def test_get_missing_role_by_name():
    with pytest.raises(ResourceNotFoundError):
        await get_role_by_name('not existing')


@pytest.mark.asyncio
async def test_get_deleted_role_by_id(db_session):
    with pytest.raises(ResourceDeletedError):
        await delete_role_by_id(3)
        await get_role_by_id(3)


@pytest.mark.asyncio
async def test_get_deleted_role_by_name(db_session):
    with pytest.raises(ResourceDeletedError):
        await get_role_by_name('new_role')
