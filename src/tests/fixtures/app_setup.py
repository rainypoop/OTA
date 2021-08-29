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
def user_bearer(client) -> dict:
    header = {
        'x-api-key': 'secret'
    }
    data = {
        'username': 'user',
        'password': '123456'
    }
    return {'Authorization': 'Bearer ' + client.post('/login', json=data, headers=header).json()['jwt']}
