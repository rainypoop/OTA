from datetime import datetime
from typing import Optional

from pydantic import BaseModel, constr

from src.api.schema.commons import SchemaWithLocalizedTime


class UserSchema(SchemaWithLocalizedTime):
    id: int
    username: constr(max_length=30)
    password: str
    role_id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]


class UserIn(BaseModel):
    username: constr(max_length=30)
    password: constr(min_length=6)


class UserOut(BaseModel):
    username: str

    class Config:
        orm_mode = True
