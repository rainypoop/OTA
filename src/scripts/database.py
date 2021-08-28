import alembic.config

from sqlalchemy_utils import database_exists, create_database, drop_database

from src.config.config import get_settings

_settings = get_settings()


def create():
    if not database_exists(_settings.database_url):
        create_database(_settings.database_url)
        print(f'Database `{_settings.database_name}` created!')


def drop():
    if database_exists(_settings.database_url):
        if input("Are you sure? (y/n)") == "y":
            if input("Are you really sure? (y/n)") == "y":
                drop_database(_settings.database_url)
                print(f'Database `{_settings.database_name}` dropped!')


def migrate():
    alembic_args = [
        'upgrade', 'head',
    ]

    alembic.config.main(argv=alembic_args)
