"""user_seeds

Revision ID: 91b3faf44729
Revises: 495705bb7749
Create Date: 2021-08-28 22:12:17.532868

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
from src.api.controllers.user import create_user
from src.api.models.user import User
from src.seeds.user_seeds import USER_SEEDS

revision = '91b3faf44729'
down_revision = '495705bb7749'
branch_labels = None
depends_on = None


def upgrade():
    from src.orm.db_setup import DBSession
    for user in USER_SEEDS:
        create_user(DBSession(), **user)


def downgrade():
    pass
