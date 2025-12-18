"""fix ai insights timezone columns

Revision ID: 006
Revises: 005
Create Date: 2025-12-18

Ensure AI insights timestamp columns are timezone-aware (TIMESTAMP WITH TIME ZONE)
to fix datetime comparison errors with timezone-aware Python datetimes.

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '006'
down_revision = '005'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Convert timestamp columns to TIMESTAMP WITH TIME ZONE for both AI insight tables.
    """
    # Fix AI Strategist timestamps
    op.execute("""
        ALTER TABLE ai_insights_strategist
        ALTER COLUMN created_at TYPE TIMESTAMP WITH TIME ZONE
        USING created_at AT TIME ZONE 'UTC';
    """)

    op.execute("""
        ALTER TABLE ai_insights_strategist
        ALTER COLUMN expires_at TYPE TIMESTAMP WITH TIME ZONE
        USING expires_at AT TIME ZONE 'UTC';
    """)

    # Fix AI Timekeeper timestamps
    op.execute("""
        ALTER TABLE ai_insights_timekeeper
        ALTER COLUMN created_at TYPE TIMESTAMP WITH TIME ZONE
        USING created_at AT TIME ZONE 'UTC';
    """)

    op.execute("""
        ALTER TABLE ai_insights_timekeeper
        ALTER COLUMN expires_at TYPE TIMESTAMP WITH TIME ZONE
        USING expires_at AT TIME ZONE 'UTC';
    """)


def downgrade() -> None:
    """
    Revert timestamp columns back to TIMESTAMP WITHOUT TIME ZONE.
    """
    # Revert AI Strategist timestamps
    op.execute("""
        ALTER TABLE ai_insights_strategist
        ALTER COLUMN created_at TYPE TIMESTAMP WITHOUT TIME ZONE;
    """)

    op.execute("""
        ALTER TABLE ai_insights_strategist
        ALTER COLUMN expires_at TYPE TIMESTAMP WITHOUT TIME ZONE;
    """)

    # Revert AI Timekeeper timestamps
    op.execute("""
        ALTER TABLE ai_insights_timekeeper
        ALTER COLUMN created_at TYPE TIMESTAMP WITHOUT TIME ZONE;
    """)

    op.execute("""
        ALTER TABLE ai_insights_timekeeper
        ALTER COLUMN expires_at TYPE TIMESTAMP WITHOUT TIME ZONE;
    """)
