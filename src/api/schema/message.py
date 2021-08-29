from typing import List

from pydantic import BaseModel, validator, conlist

from src.core.utils import convert_to_national_number


class MessageSchema(BaseModel):
    event_id: int
    message: str
    phone_numbers: conlist(item_type=str, min_items=1)

    @validator('phone_numbers', each_item=True)
    def convert_to_national_number(cls, value):
        return convert_to_national_number(value)


class MessageStatusSchema(BaseModel):
    sent: List[str]
    unsent: List[str]
    message: str

    @validator('sent', 'unsent', each_item=True)
    def convert_to_national_number(cls, value):
        return convert_to_national_number(value)
