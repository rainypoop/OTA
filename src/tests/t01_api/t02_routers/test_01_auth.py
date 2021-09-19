import asyncio
from datetime import datetime

import pytest
from fastapi import status

from src.api.controllers.user import create_user, get_user_by_username, delete_user_by_id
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


def test_410_auth_login_api_key_deleted_username(client):
    async def create_and_delete():
        await create_user('deleted_user_auth_crud', '123456', 'admin')
        user = await get_user_by_username('deleted_user_auth_crud')
        await delete_user_by_id(user.id)

    asyncio.get_event_loop().run_until_complete(create_and_delete())
    header = {
        'x-api-key': 'secret'
    }
    data = {
        'username': 'deleted_user_auth_crud',
        'password': '123456'
    }
    resp = client.post('/login', json=data, headers=header)

    assert resp.status_code == status.HTTP_410_GONE
