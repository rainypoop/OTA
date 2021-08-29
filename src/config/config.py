from __future__ import annotations

from typing import Union

from src.config.testing import get_test_settings
from src.core.settings import Settings, StagingEnvironment, APIMetadata
from src.scripts.settings import read_toml

_settings: Union[Settings, None] = None

API_METADATA = APIMetadata(
    title="MessageBlastingAPI",
    version="1.0"
)


def get_settings(environment: str = None, override: bool = False) -> Settings:
    """Create a Settings object and save as a global variable. Return this value everytime this function is called."""
    global _settings

    if _settings is None or override:
        if environment is not None:
            environment = StagingEnvironment(environment)

        if environment == StagingEnvironment.testing:
            _settings = get_test_settings(API_METADATA)
        else:
            settings = read_toml()
            environment = settings.environment

            if environment == StagingEnvironment.testing:
                _settings = get_test_settings(API_METADATA)
            elif environment == StagingEnvironment.development:
                _settings = settings.dev
                _settings.api_metadata = API_METADATA
            elif environment == StagingEnvironment.production:
                _settings = settings.prod
                _settings.api_metadata = API_METADATA

    return _settings
