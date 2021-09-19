from datetime import datetime

from pymysql import IntegrityError
from sqlalchemy.orm import Session

from src.api.models.role import Role
from src.api.schema.role import RoleSchema
from src.core.exceptions import ResourceDuplicateError, ResourceDeletedError, ResourceNotFoundError
from src.orm.db_setup import database


async def create_role(role: str):
    try:
        values = {
            Role.role.name: role,
            Role.created_at: datetime.utcnow(),
            Role.updated_at: datetime.utcnow()
        }

        query = Role.__table__.insert(values=values)
        await database.execute(query=query)
    except IntegrityError:
        raise ResourceDuplicateError


async def get_role_by_id(id: int) -> RoleSchema:
    query = Role.__table__.select(whereclause=Role.id == id)
    role_details = await database.fetch_one(query)
    if role_details is not None:
        role = RoleSchema(**role_details)
        if role.deleted_at is not None:
            raise ResourceDeletedError
    else:
        raise ResourceNotFoundError
    return role


async def get_role_by_name(role: str) -> RoleSchema:
    query = Role.__table__.select(whereclause=Role.role == role)
    role_details = await database.fetch_one(query)
    if role_details is not None:
        role = RoleSchema(**role_details)
        if role.deleted_at is not None:
            raise ResourceDeletedError
    else:
        raise ResourceNotFoundError
    return role


async def delete_role_by_id(id: int) -> None:
    values = {
        Role.deleted_at: datetime.utcnow()
    }
    query = Role.__table__.update(
        whereclause=Role.id == id,
        values=values
    )

    await database.execute(query)
