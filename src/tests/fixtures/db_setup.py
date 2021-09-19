import pytest
from sqlalchemy.orm import Session

from src.orm.db_setup import DBSession, database
from src.scripts.database import create, migrate, drop


@pytest.fixture(autouse=True, scope="session")
def db_setup_teardown():
    drop(force_drop=True)
    create()
    migrate()
    yield
    # drop(force_drop=True)


@pytest.fixture
def db_session() -> Session:
    try:
        a = DBSession()
        yield a
    finally:
        a.close()
