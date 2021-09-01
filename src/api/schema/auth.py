from datetime import datetime, timedelta
from time import sleep
from typing import Optional

from pydantic import BaseModel

from src.api.models.user import User
from src.config.config import get_settings

settings = get_settings()


class Token(BaseModel):
    jwt: str


class TokenData(BaseModel):
    sub: int
    role: str
    exp: datetime

    @classmethod
    def from_user(cls, user: User):
        exp: datetime = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
        return cls(
            sub=user.id,
            role=user.role.role,
            exp=exp
        )
