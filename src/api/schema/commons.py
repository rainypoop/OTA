from datetime import datetime, timezone, timedelta

from pydantic import BaseModel


class SchemaWithLocalizedTime(BaseModel):
    class Config:
        json_encoders = {
            datetime: lambda dt: dt.
                replace(tzinfo=timezone.utc).
                astimezone(tz=timezone(timedelta(hours=8))).
                isoformat()
        }
