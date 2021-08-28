import os

__all__ = []

# Use the following import statement to include all models (used in alembic env.py):
# from api.models import *

for file in os.listdir(os.path.dirname(__file__)):
    if not file.startswith("__"):
        if file.endswith(".py"):
            if not file.endswith("__.py"):
                __all__.append(file[:-3])
