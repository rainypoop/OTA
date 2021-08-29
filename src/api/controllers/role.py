from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.api.models.role import Role
from src.core.exceptions import ResourceDuplicateError, ResourceDeletedError, ResourceNotFoundError


def create_role(session: Session, role: str) -> Role:
    try:
        role = Role(role=role)
        session.add(role)
        session.commit()
        return role
    except IntegrityError:
        session.rollback()
        raise ResourceDuplicateError


def get_role_by_id(session: Session, id: int) -> Role:
    role = session.query(Role).filter(Role.id == id).first()
    if role is not None:
        if role.deleted_at is not None:
            raise ResourceDeletedError
    else:
        raise ResourceNotFoundError
    return role


def get_role_by_name(session: Session, role: str) -> Role:
    role = session.query(Role).filter(Role.role == role).first()
    if role is not None:
        if role.deleted_at is not None:
            raise ResourceDeletedError
    else:
        raise ResourceNotFoundError
    return role
