import pytest
from starlette.testclient import TestClient

from src.main import get_app


@pytest.fixture(scope='session')
def client() -> TestClient:
    return TestClient(get_app())
