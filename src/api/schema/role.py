from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class RoleSchema(BaseModel):
    id: int
    role: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
