from datetime import datetime

from pydantic import BaseModel, constr

from src.api.schema.commons import SchemaWithLocalizedTime


class UserModel(SchemaWithLocalizedTime):
    id: int
    username: constr(max_length=30)
    password: str
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime


class UserIn(BaseModel):
    username: constr(max_length=30)
    password: constr(min_length=6)


class UserOut(BaseModel):
    username: str

    class Config:
        orm_mode = True
