import pytest

from src.config.config import get_settings

get_settings('test', override=True)

from src.tests.fixtures.db_setup import db_setup_teardown, db_session
from src.tests.fixtures.app_setup import event_loop, connect_async, client, admin_bearer, user_token_1, user_token_2, \
    user_bearer_1, \
    user_bearer_2
