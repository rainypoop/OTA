import os

import toml

from src.core.consts import TOML_FILE
from src.core.settings import StagingEnvironment, Settings, TOMLSettings


def generate_default_toml(overwrite: bool = False):
    if not os.path.exists(TOML_FILE) or overwrite:
        print('Generating settings.toml')
        defaults = {'environment': StagingEnvironment.development.value}

        for env in StagingEnvironment:
            if env != StagingEnvironment.testing:
                defaults[env.value] = Settings.get_default_values()

        with open(TOML_FILE, 'w') as file:
            toml.dump(defaults, file)
    else:
        print('Settings.toml already exists')


def read_toml():
    set = toml.load(TOML_FILE)
    set['dev']['environment'] = StagingEnvironment.development
    set['prod']['environment'] = StagingEnvironment.production
    return TOMLSettings(**set)
