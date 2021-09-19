from jose import jwt, JWTError, ExpiredSignatureError
from pydantic import ValidationError
from sqlalchemy.orm import Session

from src.api.controllers.user import get_user_by_username
from src.api.dependencies.get_hasher import hasher
from src.api.models.user import User
from src.api.schema.auth import TokenData
from src.api.schema.user import UserSchema
from src.config.config import get_settings
from src.core.exceptions import InvalidUserCredentials, InvalidToken, ExpiredToken

settings = get_settings()


async def authenticate_user(username: str, password: str) -> UserSchema:
    user = await get_user_by_username(username)
    if hasher.verify(password, user.password):
        return user
    raise InvalidUserCredentials


async def create_access_token(user: UserSchema) -> str:
    claims = await TokenData.from_user(user)
    claims.sub = str(claims.sub)

    encoded_jwt = jwt.encode(claims.dict(exclude_none=True), settings.secret_key,
                             algorithm=settings.access_token_algorithm)
    return encoded_jwt


def decode_access_token(token: str) -> TokenData:
    try:
        decoded = jwt.decode(token, settings.secret_key, algorithms=[settings.access_token_algorithm])
        return TokenData(**decoded)
    except ExpiredSignatureError:
        raise ExpiredToken
    except JWTError:
        raise InvalidToken
    except ValidationError:
        raise InvalidToken
