"""Add AIInsightTimekeeper table for AI schedule recommendations

Revision ID: 003
Revises: 002
Create Date: 2025-12-16

Creates ai_insights_timekeeper table for storing AI-generated study schedules.
Insights expire after 24 hours to ensure schedules adapt to task changes.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '003'
down_revision: Union[str, None] = '002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Create ai_insights_timekeeper table.

    Table stores AI-generated study schedules from The Timekeeper agent.
    Each insight includes:
    - Schedule blocks array (study sessions and breaks) as JSONB
    - Reasoning text explaining scheduling strategy
    - List of affected task IDs
    - Creation and expiration timestamps (24 hour TTL)
    """

    # Create ai_insights_timekeeper table
    op.create_table(
        'ai_insights_timekeeper',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('schedule_blocks', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('reasoning', sa.Text(), nullable=False),
        sa.Column('affected_task_ids', postgresql.ARRAY(postgresql.UUID(as_uuid=True)), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )

    # Create indexes for efficient queries
    op.create_index('ix_ai_insights_timekeeper_id', 'ai_insights_timekeeper', ['id'])
    op.create_index('ix_ai_insights_timekeeper_user_id', 'ai_insights_timekeeper', ['user_id'])
    op.create_index('ix_ai_insights_timekeeper_created_at', 'ai_insights_timekeeper', ['created_at'])
    op.create_index('ix_ai_insights_timekeeper_expires_at', 'ai_insights_timekeeper', ['expires_at'])

    # Composite indexes for common query patterns
    op.create_index(
        'ix_ai_insights_timekeeper_user_created',
        'ai_insights_timekeeper',
        ['user_id', 'created_at']
    )
    op.create_index(
        'ix_ai_insights_timekeeper_user_expires',
        'ai_insights_timekeeper',
        ['user_id', 'expires_at']
    )


def downgrade() -> None:
    """
    Drop ai_insights_timekeeper table and all indexes.

    Removes all Timekeeper schedule data. This operation is irreversible.
    """

    # Drop composite indexes
    op.drop_index('ix_ai_insights_timekeeper_user_expires', 'ai_insights_timekeeper')
    op.drop_index('ix_ai_insights_timekeeper_user_created', 'ai_insights_timekeeper')

    # Drop single-column indexes
    op.drop_index('ix_ai_insights_timekeeper_expires_at', 'ai_insights_timekeeper')
    op.drop_index('ix_ai_insights_timekeeper_created_at', 'ai_insights_timekeeper')
    op.drop_index('ix_ai_insights_timekeeper_user_id', 'ai_insights_timekeeper')
    op.drop_index('ix_ai_insights_timekeeper_id', 'ai_insights_timekeeper')

    # Drop table
    op.drop_table('ai_insights_timekeeper')
