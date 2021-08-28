from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from src.orm.db_setup import Base
from src.orm.mixins import TimeMixin


class User(TimeMixin, Base):
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True)
    username = Column(String(30), nullable=False, unique=True)
    password = Column(String(60), nullable=False)
    role_id = Column(Integer, ForeignKey('role.id'))

    role = relationship('Role', backref='user')
