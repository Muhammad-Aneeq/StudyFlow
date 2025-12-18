"""rename metadata column to event_metadata

Revision ID: 005
Revises: 004
Create Date: 2025-12-18

Fix column name mismatch between migration and model.
Model expects 'event_metadata' but migration created 'metadata'.

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '005'
down_revision = '004'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Rename 'metadata' column to 'event_metadata' to match model definition.
    """
    op.alter_column(
        'activity_stream_entries',
        'metadata',
        new_column_name='event_metadata',
        existing_type=sa.dialects.postgresql.JSONB(),
        existing_nullable=False,
        existing_server_default='{}'
    )


def downgrade() -> None:
    """
    Rename 'event_metadata' back to 'metadata'.
    """
    op.alter_column(
        'activity_stream_entries',
        'event_metadata',
        new_column_name='metadata',
        existing_type=sa.dialects.postgresql.JSONB(),
        existing_nullable=False,
        existing_server_default='{}'
    )
