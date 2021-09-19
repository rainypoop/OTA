import re
import urllib.parse
from enum import Enum
from typing import Optional, List

from pydantic import BaseModel


class StagingEnvironment(Enum):
    development = "dev"
    production = "prod"
    testing = "test"


class APIMetadata(BaseModel):
    title: str
    version: str
    description: Optional[str]


class CORSSettings(BaseModel):
    allow_origins: List[str] = ["*"]
    allow_credentials: List[str] = ["*"]
    allow_methods: List[str] = ["*"]
    allow_headers: bool = True


class Settings(BaseModel):
    # Environment
    environment: StagingEnvironment

    # Secret key
    secret_key: str

    # Server settings
    host: str = 'localhost'
    port: int = 8000

    # Database server settings
    database_host: str = 'localhost'
    database_port: int = 3306
    database_username: str = 'user'
    database_password: str = '123456'

    # JWT Expiry
    access_token_expire_minutes: int = 30
    access_token_algorithm: str = "HS256"

    # CORS settings
    cors_settings: CORSSettings = CORSSettings()

    # API metadata
    api_metadata: Optional[APIMetadata]

    @property
    def database_url_sync(self) -> str:
        return f"mysql+pymysql://" \
               f"{self.database_username}" \
               f"{':' + urllib.parse.quote_plus(self.database_password) if self.database_password else ''}" \
               f"@{self.database_host}" \
               f"{':' + str(self.database_port) if self.database_port else ''}" \
               f"/{self.database_name}"

    @property
    def database_url_async(self) -> str:
        return f"mysql://" \
               f"{self.database_username}" \
               f"{':' + urllib.parse.quote_plus(self.database_password) if self.database_password else ''}" \
               f"@{self.database_host}" \
               f"{':' + str(self.database_port) if self.database_port else ''}" \
               f"/{self.database_name}"

    @property
    def database_name(self) -> str:
        """
        Get the database name from the API title and production environment.

        Result:
            Changes all consecutive non-alphanumeric characters in the api title and replaces them with "_".
            Concatenates this replaced string with the environment

        Example:
            API title = "New magic API!!!!"

            dev_db_name = "new_magic_api_development"

            test_db_name = "new_magic_api_testing"

            prod_db_name = "new_magic_api_production"
        """
        return re.sub('[^0-9a-zA-Z]+', '_', (self.api_metadata.title + "_" + self.environment.value).lower())

    @classmethod
    def get_default_values(cls):
        fields = {}
        for field, model in cls.__fields__.items():
            if model.type_ is str:
                if model.default is None:
                    fields[field] = "string_value"
                else:
                    fields[field] = model.default
            elif model.type_ is int:
                if model.default is None:
                    fields[field] = 1234
                else:
                    fields[field] = model.default
        return fields


class TOMLSettings(BaseModel):
    environment: StagingEnvironment
    dev: Settings
    prod: Settings
