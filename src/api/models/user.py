from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime

from src.orm.db_setup import Base
from src.orm.mixins import TimeMixin


class User(TimeMixin, Base):
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True)
    username = Column(String(30), nullable=False, unique=True)
    password = Column(String, nullable=False)
