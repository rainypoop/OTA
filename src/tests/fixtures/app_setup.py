import pytest
from starlette.testclient import TestClient

from src.main import get_app


@pytest.fixture(scope='session')
def client() -> TestClient:
    return TestClient(get_app())


@pytest.fixture(scope='session')
def admin_bearer(client) -> dict:
    header = {
        'x-api-key': 'secret'
    }
    data = {
        'username': 'admin',
        'password': '123456'
    }
    return {'Authorization': 'Bearer ' + client.post('/login', json=data, headers=header).json()['jwt']}


@pytest.fixture(scope='session')
def user_token_1(client) -> str:
    header = {
        'x-api-key': 'secret'
    }
    data = {
        'username': 'user1',
        'password': '123456'
    }
    return client.post('/login', json=data, headers=header).json()['jwt']


@pytest.fixture(scope='session')
def user_token_2(client) -> str:
    header = {
        'x-api-key': 'secret'
    }
    data = {
        'username': 'user2',
        'password': '123456'
    }
    return client.post('/login', json=data, headers=header).json()['jwt']


@pytest.fixture(scope='session')
def user_bearer_1(user_token_1) -> dict:
    return {'Authorization': 'Bearer ' + user_token_1}


@pytest.fixture(scope='session')
def user_bearer_2(user_token_2) -> dict:
    return {'Authorization': 'Bearer ' + user_token_2}
