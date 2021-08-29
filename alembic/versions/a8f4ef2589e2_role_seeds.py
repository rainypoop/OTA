"""role_seeds

Revision ID: a8f4ef2589e2
Revises: f6bbfb65b5e3
Create Date: 2021-08-28 21:46:34.240999

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
from src.api.controllers.role import create_role
from src.api.models.role import Role
from src.seeds.role_seeds import ROLE_SEEDS

revision = 'a8f4ef2589e2'
down_revision = 'f6bbfb65b5e3'
branch_labels = None
depends_on = None


def upgrade():
    with op.get_context().autocommit_block():
        op.bulk_insert(Role.__table__, ROLE_SEEDS)


def downgrade():
    pass
