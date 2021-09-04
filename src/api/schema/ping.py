from pydantic import BaseModel


class Ping(BaseModel):
    version: str
