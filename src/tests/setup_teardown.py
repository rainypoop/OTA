import logging

import pytest

from src.config.config import get_settings

get_settings('test', override=True)

from src.orm.db_setup import DBSession
from src.scripts.database import create, migrate, drop


@pytest.fixture(autouse=True, scope="module")
def db_setup_teardown():
    drop(force_drop=True)
    create()
    migrate()
    yield
    drop(force_drop=True)


@pytest.fixture
def db_session():
    a = DBSession()
    yield a
    a.close()
