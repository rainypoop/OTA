from datetime import datetime

from sqlalchemy import Column, DateTime
from sqlalchemy.orm import declared_attr


class TimeMixin(object):
    @declared_attr
    def created_at(self):
        return Column(DateTime, nullable=False, default=datetime.utcnow)

    @declared_attr
    def updated_at(self):
        return Column(DateTime, nullable=False, default=datetime.utcnow)

    @declared_attr
    def deleted_at(self):
        return Column(DateTime)
