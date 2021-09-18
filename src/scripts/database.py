import alembic.config

from sqlalchemy_utils import database_exists, create_database, drop_database

from src.config.config import get_settings

_settings = get_settings()


def create():
    if not database_exists(_settings.database_url_sync):
        create_database(_settings.database_url_sync)
        print(f'Database `{_settings.database_name}` created!')


def drop(force_drop: bool = False):
    if database_exists(_settings.database_url_sync):
        if force_drop or input("Are you sure? (y/n)") == "y":
            if force_drop or input("Are you really sure? (y/n)") == "y":
                drop_database(_settings.database_url_sync)
                print(f'Database `{_settings.database_name}` dropped!')


def migrate():
    alembic_args = [
        'upgrade', 'head',
    ]

    alembic.config.main(argv=alembic_args)
