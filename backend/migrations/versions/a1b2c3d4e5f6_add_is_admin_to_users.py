"""Add is_admin to users

Revision ID: a1b2c3d4e5f6
Revises: de18d050a90f
Create Date: 2024-12-14 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a1b2c3d4e5f6'
down_revision = 'de18d050a90f'
branch_labels = None
depends_on = None


def upgrade():
    # Add is_admin column to users table
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('is_admin', sa.Boolean(), nullable=True, server_default='0'))


def downgrade():
    # Remove is_admin column from users table
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('is_admin')
