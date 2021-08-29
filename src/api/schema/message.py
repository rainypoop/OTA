from typing import List

import phonenumbers
from pydantic import BaseModel, validator


class MessageSchema(BaseModel):
    event_id: int
    message: str
    phone_numbers: List[str]

    @validator('phone_numbers', pre=True)
    def validate_phone_list_length(cls, input_list: List[str]):
        return input_list or None

    @validator('phone_numbers', each_item=True)
    def convert_to_national_number(cls, value):
        try:
            return str(phonenumbers.parse(value, 'PH').national_number)
        except phonenumbers.NumberParseException:
            text = f"The `{value}` is not a valid phone number"
            raise ValueError(text)
