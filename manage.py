import asyncio
from argparse import ArgumentParser

import uvicorn

from src.config.config import get_settings
from src.scripts.settings import generate_default_toml

cli = ArgumentParser()
subparsers = cli.add_subparsers(dest="subcommand")


def argument(*name_or_flags, **kwargs):
    """Convenience function to properly format arguments to pass to the
    subcommand decorator.
    """
    return (list(name_or_flags), kwargs)


def subcommand(args=[], parent=subparsers):
    """Decorator to define a new subcommand in a sanity-preserving way.
    The function will be stored in the ``func`` variable when the parser
    parses arguments so that it can be called directly like so::
        args = cli.parse_args()
        args.func(args)
    Usage example::
        @subcommand([argument("-d", help="Enable debug mode", action="store_true")])
        def subcommand(args):
            print(args)
    Then on the command line::
        $ python cli.py subcommand -d
    """

    def decorator(func):
        parser = parent.add_parser(func.__name__, description=func.__doc__)
        for arg in args:
            parser.add_argument(*arg[0], **arg[1])
        parser.set_defaults(func=func)

    return decorator


@subcommand([argument("-o", "--overwrite", help="Overwrite the settings.toml to default values", action="store_true")])
def setup_config(args):
    generate_default_toml(args.overwrite)


@subcommand()
def create_db(args):
    # Create the database and migrate to the latest migration
    from src.scripts.database import create
    create()


@subcommand()
def migrate_db(args):
    # Create the database and migrate to the latest migration
    from src.scripts.database import migrate
    migrate()


@subcommand()
def drop_db(args):
    # Drop the database if exists
    from src.scripts.database import drop
    drop()


@subcommand()
def reset_db(args):
    # Drop, create and migrate
    from src.scripts.database import drop, create, migrate
    drop()
    create()
    migrate()


@subcommand()
def start(args):
    from src.main import get_app
    uvicorn.run(get_app(), host="0.0.0.0", port=get_settings().port, log_level="info")


@subcommand(
    [argument("-u", "--username", help="The username of the new user, max length is 30.", required=True),
     argument("-p", "--password", help="The password of the new user, min length is 6.", required=True)
     ])
def create_user(args):
    from src.orm.db_setup import database
    from src.api.controllers.user import create_user as c_u
    from src.core.exceptions import UsernameTakenError

    if len(args.username.strip()) > 30:
        print("Max username length is 30.")
        return

    if len(args.password.strip()) < 6:
        print("Min password length is 6.")
        return

    async def task():
        try:
            await database.connect()
            await c_u(username=args.username.strip(), password=args.password.strip(), role='texter')
            print(f"{args.username} added successfully!")
        except UsernameTakenError:
            print("Username is already taken.")

    asyncio.get_event_loop().run_until_complete(task())


if __name__ == "__main__":
    args = cli.parse_args()
    if args.subcommand is None:
        cli.print_help()
    else:
        args.func(args)
