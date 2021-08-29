from datetime import datetime

import pytest

from src.api.controllers.user import create_user, get_user_by_id, get_user_by_username
from src.core.exceptions import UsernameTakenError, UserNotRegisteredError, UserDeletedError


def test_create_user_new(db_session):
    new_user = create_user(db_session, 'new_user1', 'password', 'admin')
    assert new_user is not None
    assert new_user.id == 4


def test_user_user_existing(db_session):
    with pytest.raises(UsernameTakenError):
        create_user(db_session, 'new_user1', 'password', 'admin')


def test_get_existing_user_by_id(db_session):
    admin = get_user_by_id(db_session, 1)
    assert admin is not None
    assert admin.username == 'admin'
    assert admin.id == 1


def test_get_missing_user_by_id(db_session):
    with pytest.raises(UserNotRegisteredError):
        get_user_by_id(db_session, 999)


def test_get_existing_user_by_username(db_session):
    admin = get_user_by_username(db_session, 'admin')
    assert admin is not None
    assert admin.username == 'admin'
    assert admin.id == 1


def test_get_missing_user_by_username(db_session):
    with pytest.raises(UserNotRegisteredError):
        get_user_by_username(db_session, 'not existing')


def test_get_deleted_user_by_id(db_session):
    new_user = get_user_by_id(db_session, 4)
    new_user.deleted_at = datetime.utcnow()
    db_session.commit()

    with pytest.raises(UserDeletedError):
        get_user_by_id(db_session, 4)


def test_get_deleted_user_by_username(db_session):
    with pytest.raises(UserDeletedError):
        get_user_by_username(db_session, 'new_user')
