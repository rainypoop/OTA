from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.api.controllers.role import get_role_by_name
from src.api.dependencies.get_hasher import hasher
from src.api.models.user import User
from src.core.exceptions import UsernameTakenError, UserDeletedError, UserNotRegisteredError


def create_user(session: Session, username: str, password: str, role: str) -> User:
    try:
        hashed_password = hasher.hash(password)

        user = User(username=username, password=hashed_password)
        user.role = get_role_by_name(session, role)

        session.add(user)
        session.commit()
        return user
    except IntegrityError:
        session.rollback()
        raise UsernameTakenError


def get_user_by_id(session: Session, id: int) -> User:
    user = session.query(User).filter(User.id == id).first()
    if user is not None:
        if user.deleted_at is not None:
            raise UserDeletedError
    else:
        raise UserNotRegisteredError
    return user


def get_user_by_username(session: Session, username: str) -> User:
    user = session.query(User).filter(User.username == username).first()
    if user is not None:
        if user.deleted_at is not None:
            raise UserDeletedError
    else:
        raise UserNotRegisteredError
    return user
