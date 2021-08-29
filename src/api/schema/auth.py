from datetime import datetime, timedelta

from pydantic import BaseModel

from src.api.models.user import User
from src.config.config import get_settings

settings = get_settings()


class Token(BaseModel):
    jwt: str


class TokenData(BaseModel):
    sub: str
    role: str
    exp: datetime = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)

    @classmethod
    def from_user(cls, user: User):
        return cls(
            sub=user.id,
            role=user.role.role
        )
