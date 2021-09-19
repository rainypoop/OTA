from datetime import datetime

from pymysql import IntegrityError
from sqlalchemy.orm import Session

from src.api.controllers.role import get_role_by_name
from src.api.dependencies.get_hasher import hasher
from src.api.models.user import User
from src.api.schema.user import UserSchema
from src.core.exceptions import UsernameTakenError, UserDeletedError, UserNotRegisteredError
from src.orm.db_setup import database


async def create_user(username: str, password: str, role: str):
    try:
        role_details = await get_role_by_name(role)
        values = {
            User.username.name: username,
            User.password.name: hasher.hash(password),
            User.role_id.name: role_details.id,
            User.created_at.name: datetime.utcnow(),
            User.updated_at.name: datetime.utcnow()
        }

        query = User.__table__.insert(values=values)
        await database.execute(query)
    except IntegrityError:
        raise UsernameTakenError


async def get_user_by_id(id: int) -> UserSchema:
    query = User.__table__.select(whereclause=User.id == id)
    user_details = await database.fetch_one(query)
    if user_details is not None:
        user = UserSchema(**user_details)
        if user.deleted_at is not None:
            raise UserDeletedError
    else:
        raise UserNotRegisteredError
    return user


async def get_user_by_username(username: str) -> UserSchema:
    query = User.__table__.select(whereclause=User.username == username)
    user_details = await database.fetch_one(query)
    if user_details is not None:
        user = UserSchema(**user_details)
        if user.deleted_at is not None:
            raise UserDeletedError
    else:
        raise UserNotRegisteredError
    return user


async def delete_user_by_id(id: int) -> None:
    values = {
        User.deleted_at: datetime.utcnow()
    }
    query = User.__table__.update(
        whereclause=User.id == id,
        values=values
    )

    await database.execute(query)
