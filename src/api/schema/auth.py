from pydantic import BaseModel


class Token(BaseModel):
    jwt: str


class TokenData(BaseModel):
    sub: str
    role: str
