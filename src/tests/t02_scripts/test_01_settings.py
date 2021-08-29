import os

from src.core.consts import TOML_FILE
from src.scripts.settings import generate_default_toml


def test_generate_default_toml():
    if os.path.exists(TOML_FILE):
        return
    else:
        generate_default_toml()
        assert os.path.exists(TOML_FILE) is True
        os.remove(TOML_FILE)
        assert os.path.exists(TOML_FILE) is False
