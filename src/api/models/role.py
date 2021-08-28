from sqlalchemy import Column, Integer, String

from src.orm.db_setup import Base
from src.orm.mixins import TimeMixin


class Role(TimeMixin, Base):
    # Constants
    ADMIN = "admin"
    TEXTER = "texter"

    __tablename__ = 'role'
    id = Column(Integer, primary_key=True)
    role = Column(String(10), nullable=False, unique=True)
