from sqlalchemy import Column, Integer, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship

from src.orm.db_setup import Base
from src.orm.mixins import TimeMixin


class Message(TimeMixin, Base):
    __tablename__ = 'message'
    event_id = Column(Integer, primary_key=True)
    message = Column(Text, nullable=False)
    sender_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    texter_id = Column(Integer, ForeignKey('user.id'), nullable=True)
    is_finished = Column(Boolean, default=False, nullable=False)

    sender = relationship('User', foreign_keys=[sender_id])
    texter = relationship('User', foreign_keys=[texter_id])
