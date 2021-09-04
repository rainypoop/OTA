from datetime import datetime

from fastapi import status

from src.api.controllers.user import create_user
from src.tests.fixtures.db_setup import db_session


def test_401_auth_login_no_api_key(client):
    resp = client.post('/login')
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED


def test_422_auth_login_api_key_no_body(client):
    header = {
        'x-api-key': 'secret'
    }
    resp = client.post('/login', headers=header)

    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_422_auth_login_api_key_username_only(client):
    header = {
        'x-api-key': 'secret'
    }
    data = {
        'username': 'admin'
    }
    resp = client.post('/login', json=data, headers=header)

    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_422_auth_login_api_key_password_only(client):
    header = {
        'x-api-key': 'secret'
    }
    data = {
        'password': '123456'
    }
    resp = client.post('/login', json=data, headers=header)

    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_422_auth_login_api_key_username_password_password_less_than_6_chars(client):
    header = {
        'x-api-key': 'secret'
    }
    data = {
        'username': 'admin',
        'password': '12'
    }
    resp = client.post('/login', json=data, headers=header)

    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_200_auth_login_api_key_username_password_correct(client):
    header = {
        'x-api-key': 'secret'
    }
    data = {
        'username': 'admin',
        'password': '123456'
    }
    resp = client.post('/login', json=data, headers=header)

    assert resp.status_code == status.HTTP_200_OK


def test_401_auth_login_api_key_username_password_wrong_password(client):
    header = {
        'x-api-key': 'secret'
    }
    data = {
        'username': 'admin',
        'password': '1234567'
    }
    resp = client.post('/login', json=data, headers=header)

    assert resp.status_code == status.HTTP_401_UNAUTHORIZED


def test_404_auth_login_api_key_missing_username(client):
    header = {
        'x-api-key': 'secret'
    }
    data = {
        'username': 'missing username',
        'password': '123456'
    }
    resp = client.post('/login', json=data, headers=header)

    assert resp.status_code == status.HTTP_404_NOT_FOUND


def test_410_auth_login_api_key_deleted_username(client, db_session):
    create_user(db_session, 'deleted_user_auth_crud', '123456', 'admin').deleted_at = datetime.now()
    db_session.commit()

    header = {
        'x-api-key': 'secret'
    }
    data = {
        'username': 'deleted_user_auth_crud',
        'password': '123456'
    }
    resp = client.post('/login', json=data, headers=header)

    assert resp.status_code == status.HTTP_410_GONE
