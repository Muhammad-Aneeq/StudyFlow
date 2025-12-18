"""fix activity stream timezone column

Revision ID: 007
Revises: 006
Create Date: 2025-12-18

Ensure activity_stream_entries timestamp column is timezone-aware (TIMESTAMP WITH TIME ZONE)
to fix datetime comparison errors with timezone-aware Python datetimes.

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '007'
down_revision = '006'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Convert created_at column to TIMESTAMP WITH TIME ZONE for activity_stream_entries table.
    """
    # Fix activity stream entry timestamps
    op.execute("""
        ALTER TABLE activity_stream_entries
        ALTER COLUMN created_at TYPE TIMESTAMP WITH TIME ZONE
        USING created_at AT TIME ZONE 'UTC';
    """)


def downgrade() -> None:
    """
    Revert created_at column back to TIMESTAMP WITHOUT TIME ZONE.
    """
    # Revert activity stream entry timestamps
    op.execute("""
        ALTER TABLE activity_stream_entries
        ALTER COLUMN created_at TYPE TIMESTAMP WITHOUT TIME ZONE;
    """)
