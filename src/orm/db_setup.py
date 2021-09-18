from databases import Database
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from src.config.config import get_settings

_settings = get_settings()
engine = create_engine(_settings.database_url_sync)
database = Database(_settings.database_url_async)
DBSession = sessionmaker(bind=engine)
Base = declarative_base()
