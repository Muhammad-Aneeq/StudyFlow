"""Add AIInsightStrategist table for AI priority recommendations

Revision ID: 002
Revises: 001
Create Date: 2025-12-16

Creates ai_insights_strategist table for storing AI-generated priority recommendations.
Insights expire after 24 hours to ensure recommendations stay current.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Create ai_insights_strategist table.

    Table stores AI-generated priority recommendations from The Strategist agent.
    Each insight includes:
    - Priority recommendations with scores and factors (JSONB)
    - Reasoning text explaining prioritization
    - List of affected task IDs
    - Creation and expiration timestamps (24 hour TTL)
    """

    # Create ai_insights_strategist table
    op.create_table(
        'ai_insights_strategist',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('recommended_priority', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('reasoning', sa.Text(), nullable=False),
        sa.Column('affected_task_ids', postgresql.ARRAY(postgresql.UUID(as_uuid=True)), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )

    # Create indexes for efficient queries
    op.create_index('ix_ai_insights_strategist_id', 'ai_insights_strategist', ['id'])
    op.create_index('ix_ai_insights_strategist_user_id', 'ai_insights_strategist', ['user_id'])
    op.create_index('ix_ai_insights_strategist_created_at', 'ai_insights_strategist', ['created_at'])
    op.create_index('ix_ai_insights_strategist_expires_at', 'ai_insights_strategist', ['expires_at'])

    # Composite indexes for common query patterns
    op.create_index(
        'ix_ai_insights_strategist_user_created',
        'ai_insights_strategist',
        ['user_id', 'created_at']
    )
    op.create_index(
        'ix_ai_insights_strategist_user_expires',
        'ai_insights_strategist',
        ['user_id', 'expires_at']
    )


def downgrade() -> None:
    """
    Drop ai_insights_strategist table and all indexes.

    Removes all AI insight data. This operation is irreversible.
    """

    # Drop composite indexes
    op.drop_index('ix_ai_insights_strategist_user_expires', 'ai_insights_strategist')
    op.drop_index('ix_ai_insights_strategist_user_created', 'ai_insights_strategist')

    # Drop single-column indexes
    op.drop_index('ix_ai_insights_strategist_expires_at', 'ai_insights_strategist')
    op.drop_index('ix_ai_insights_strategist_created_at', 'ai_insights_strategist')
    op.drop_index('ix_ai_insights_strategist_user_id', 'ai_insights_strategist')
    op.drop_index('ix_ai_insights_strategist_id', 'ai_insights_strategist')

    # Drop table
    op.drop_table('ai_insights_strategist')
