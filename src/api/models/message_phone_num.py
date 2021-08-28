from sqlalchemy import Column, Integer, ForeignKey, Boolean

from src.orm.db_setup import Base


class MessagePhoneNumber(Base):
    __tablename__ = 'message-phone_number'
    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey('message.event_id'), nullable=False)
    phone_number = Column(Integer, nullable=False)
    is_sent = Column(Boolean, default=False, nullable=False)
