import os

from src.core.consts import TOML_FILE
from src.scripts.settings import generate_default_toml


def test_generate_default_toml():
    generate_default_toml()

    assert os.path.exists(TOML_FILE) is True
