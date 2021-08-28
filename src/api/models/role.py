from enum import Enum

from sqlalchemy import Column, Integer, String

from src.orm.db_setup import Base
from src.orm.mixins import TimeMixin


class Role(TimeMixin, Base):
    __tablename__ = 'role'
    id = Column(Integer, primary_key=True)
    role = Column(String(10), nullable=False, unique=True)


class ValidRoles(Enum):
    admin: str = 'admin'
    texter: str = 'texter'
