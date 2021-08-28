"""user_seeds

Revision ID: 145a94d0530f
Revises: cf358d4853a6
Create Date: 2021-08-28 11:13:36.746014

"""
from alembic import op

# revision identifiers, used by Alembic.
from src.api.models.user import User
from src.seeds.user_seeds import USER_SEEDS

revision = '145a94d0530f'
down_revision = 'cf358d4853a6'
branch_labels = None
depends_on = None


def upgrade():
    op.bulk_insert(User.__table__, USER_SEEDS)


def downgrade():
    pass
