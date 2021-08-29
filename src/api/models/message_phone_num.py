from sqlalchemy import Column, Integer, ForeignKey, Boolean

from src.orm.db_setup import Base


class MessagePhoneNumber(Base):
    __tablename__ = 'message-phone_number'
    event_id = Column(Integer, ForeignKey('message.event_id'), primary_key=True)
    phone_number = Column(Integer, primary_key=True)
    is_sent = Column(Boolean, default=False, nullable=False)
