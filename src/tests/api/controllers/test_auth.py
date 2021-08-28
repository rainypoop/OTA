from datetime import datetime

import pytest

from src.tests.setup_teardown import db_setup_teardown, db_session
from src.core.exceptions import UserNotRegisteredError, InvalidUserCredentials, UserDeletedError
from src.api.controllers.auth import authenticate_user, create_access_token, decode_access_token
from src.api.schema.auth import TokenData
from src.orm.db_setup import DBSession


def test_authenticate_user_admin(db_session):
    admin = authenticate_user(db_session, 'admin', '123456')
    assert admin is not None
    assert admin.role_id == 1


def test_authenticate_user_texter(db_session):
    texter = authenticate_user(db_session, 'user', '123456')
    assert texter is not None
    assert texter.role_id == 2


def test_authenticate_user_not_exists(db_session):
    with pytest.raises(UserNotRegisteredError):
        authenticate_user(db_session, 'missing', '123456')


def test_authenticate_user_wrong_password(db_session):
    with pytest.raises(InvalidUserCredentials):
        authenticate_user(db_session, 'admin', '1234567')


def test_authenticate_user_deleted(db_session):
    with pytest.raises(UserDeletedError):
        user = authenticate_user(db_session, 'user', '123456')
        user.deleted_at = datetime.utcnow()
        db_session.commit()

        authenticate_user(db_session, 'user', '123456')


def test_success_create_access_token(db_session):
    admin = authenticate_user(db_session, 'admin', '123456')
    token = create_access_token(admin)
    assert token is not None


def test_fail_create_access_token():
    with pytest.raises(AttributeError):
        create_access_token(object)


def test_success_decode_create_access_token(db_session):
    admin = authenticate_user(db_session, 'admin', '123456')
    token = create_access_token(admin)
    decoded = decode_access_token(token)

    assert decoded is not None
    assert type(decoded) == TokenData


def test_fail_decode_create_access_token():
    decoded = decode_access_token("str")

    assert not decoded
