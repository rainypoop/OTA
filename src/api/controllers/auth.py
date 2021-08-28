from datetime import datetime, timedelta

from jose import jwt, JWTError
from sqlalchemy.orm import Session

from src.api.controllers.user import get_user_by_username
from src.api.dependencies.get_hasher import hasher
from src.api.models.user import User
from src.api.schema.auth import TokenData
from src.config.config import get_settings
from src.core.exceptions import InvalidUserCredentials

settings = get_settings()


def authenticate_user(session: Session, username: str, password: str) -> User:
    user = get_user_by_username(session, username)
    if hasher.verify(password, user.password):
        return user
    raise InvalidUserCredentials


def create_access_token(id: str) -> str:
    claims = {
        'sub': id,
        'exp': datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    }

    encoded_jwt = jwt.encode(claims, settings.secret_key, algorithm=settings.access_token_algorithm)
    return encoded_jwt


def decode_access_token(token: str) -> TokenData:
    try:
        decoded = jwt.decode(token, settings.secret_key, algorithms=[settings.access_token_algorithm])
        return TokenData(**decoded)
    except JWTError:
        return {}
