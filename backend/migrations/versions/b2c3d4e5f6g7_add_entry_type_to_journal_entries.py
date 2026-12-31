"""Add entry_type to journal_entries

Revision ID: b2c3d4e5f6g7
Revises: a1b2c3d4e5f6
Create Date: 2024-12-14 11:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b2c3d4e5f6g7'
down_revision = 'a1b2c3d4e5f6'
branch_labels = None
depends_on = None


def upgrade():
    # Add entry_type column to journal_entries table
    with op.batch_alter_table('journal_entries', schema=None) as batch_op:
        batch_op.add_column(sa.Column('entry_type', sa.String(length=20), nullable=True, server_default='voice'))


def downgrade():
    # Remove entry_type column from journal_entries table
    with op.batch_alter_table('journal_entries', schema=None) as batch_op:
        batch_op.drop_column('entry_type')
