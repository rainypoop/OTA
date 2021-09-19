from typing import List, Optional

from pydantic import BaseModel, validator, conlist

from src.api.models.message_phone_num import MessagePhoneNumber
from src.core.utils import convert_to_national_number


class MessageSummarySchema(BaseModel):
    event_id: int
    message: str
    sender_id: int


class MessagePhoneNumberSchema(BaseModel):
    event_id: int
    texter_id: Optional[int]
    message: str
    phone_number: str
    is_sent: bool
    is_finished: bool


class MessageSendSchema(BaseModel):
    event_id: int
    message: str
    phone_numbers: conlist(item_type=str, min_items=1)

    @validator('phone_numbers', each_item=True)
    def convert_to_national_number(cls, value):
        return convert_to_national_number(value)


class MessageStatusMany(BaseModel):
    sent: List[str]
    unsent: List[str]
    message: str

    @validator('sent', 'unsent', each_item=True)
    def convert_to_national_number(cls, value):
        return convert_to_national_number(value)


class MessageStatus(BaseModel):
    status: bool
    event_id: int
    message: str
    phone_number: str

    @validator('phone_number', each_item=True)
    def convert_to_national_number(cls, value):
        return convert_to_national_number(value)


class MessageToSend(BaseModel):
    event_id: int
    message: str
    phone_number: str

    @validator('phone_number', each_item=True)
    def convert_to_national_number(cls, value):
        return convert_to_national_number(value)

    @classmethod
    def from_orm(cls, obj: MessagePhoneNumber):
        return cls(event_id=obj.event_id, message=obj.message.message, phone_number=obj.phone_number)


class MessageAcknowledge(BaseModel):
    is_success: bool
    event_id: int
    phone_number: str

    @validator('phone_number', each_item=True)
    def convert_to_national_number(cls, value):
        return convert_to_national_number(value)


class MessageResendDetails(BaseModel):
    event_id: int
    resend_numbers_count: int


class MessageResendRequest(BaseModel):
    event_id: int
    phone_numbers: conlist(item_type=str, min_items=1)

    @validator('phone_numbers', each_item=True)
    def convert_to_national_number(cls, value):
        return convert_to_national_number(value)
