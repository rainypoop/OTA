from datetime import datetime

import pytest

from src.api.controllers.role import create_role, get_role_by_id, get_role_by_name
from src.core.exceptions import ResourceDuplicateError, ResourceNotFoundError, ResourceDeletedError


def test_create_role_new(db_session):
    new_role = create_role(db_session, 'new_role')
    assert new_role is not None
    assert new_role.role == 'new_role'


def test_create_role_existing(db_session):
    with pytest.raises(ResourceDuplicateError):
        create_role(db_session, 'new_role')


def test_get_existing_role_by_id(db_session):
    admin = get_role_by_id(db_session, 1)
    assert admin.role is not None
    assert admin.role == 'admin'
    assert admin.id == 1


def test_get_missing_role_by_id(db_session):
    with pytest.raises(ResourceNotFoundError):
        get_role_by_id(db_session, 999)


def test_get_existing_role_by_name(db_session):
    admin = get_role_by_name(db_session, 'admin')
    assert admin.role is not None
    assert admin.role == 'admin'
    assert admin.id == 1


def test_get_missing_role_by_name(db_session):
    with pytest.raises(ResourceNotFoundError):
        get_role_by_name(db_session, 'not existing')


def test_get_deleted_role_by_id(db_session):
    new_role = get_role_by_id(db_session, 3)
    new_role.deleted_at = datetime.utcnow()
    db_session.commit()

    with pytest.raises(ResourceDeletedError):
        get_role_by_id(db_session, 3)


def test_get_deleted_role_by_name(db_session):
    with pytest.raises(ResourceDeletedError):
        get_role_by_name(db_session, 'new_role')
