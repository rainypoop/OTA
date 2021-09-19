from datetime import datetime, timedelta
from typing import Optional

from pydantic import BaseModel

from src.api.controllers.role import get_role_by_id
from src.api.schema.user import UserSchema
from src.config.config import get_settings

settings = get_settings()


class Token(BaseModel):
    jwt: str


class TokenData(BaseModel):
    sub: int
    role: str
    exp: Optional[datetime]

    @classmethod
    async def from_user(cls, user: UserSchema):
        if settings.access_token_expire_minutes > 0:
            exp: datetime = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
            return cls(
                sub=user.id,
                role=(await get_role_by_id(user.role_id)).role,
                exp=exp
            )
        else:
            return cls(
                sub=user.id,
                role=(await get_role_by_id(user.role_id)).role
            )
