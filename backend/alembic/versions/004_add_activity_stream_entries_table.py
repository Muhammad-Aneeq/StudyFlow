"""add activity_stream_entries table

Revision ID: 004
Revises: 003
Create Date: 2025-12-16

Activity Stream Entry table for logging all platform events including:
- Task events (created, updated, completed, deleted)
- AI agent actions (Strategist analysis, Timekeeper scheduling)
- System notifications (deadline reminders, overdue alerts)

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB


# revision identifiers, used by Alembic.
revision = '004'
down_revision = '003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Create activity_stream_entries table with indexes.

    Table stores all platform events with JSONB metadata for flexible event data.
    """
    # Create event_type enum
    event_type_enum = sa.Enum(
        'task_created',
        'task_updated',
        'task_completed',
        'task_deleted',
        'strategist_analysis',
        'timekeeper_schedule',
        'deadline_reminder',
        'overdue_alert',
        name='eventtype',
        create_type=True
    )

    # Create activity_stream_entries table
    op.create_table(
        'activity_stream_entries',
        sa.Column('id', UUID(), nullable=False),
        sa.Column('user_id', UUID(), nullable=False),
        sa.Column('task_id', UUID(), nullable=True),
        sa.Column('event_type', event_type_enum, nullable=False),
        sa.Column('description', sa.String(length=1000), nullable=False),
        sa.Column('metadata', JSONB(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['task_id'], ['tasks.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create indexes for efficient querying
    op.create_index('ix_activity_stream_entries_id', 'activity_stream_entries', ['id'])
    op.create_index('ix_activity_stream_entries_user_id', 'activity_stream_entries', ['user_id'])
    op.create_index('ix_activity_stream_entries_task_id', 'activity_stream_entries', ['task_id'])
    op.create_index('ix_activity_stream_entries_event_type', 'activity_stream_entries', ['event_type'])
    op.create_index('ix_activity_stream_entries_created_at', 'activity_stream_entries', ['created_at'])

    # Composite indexes for common query patterns
    op.create_index(
        'ix_activity_stream_entries_user_created',
        'activity_stream_entries',
        ['user_id', 'created_at']
    )
    op.create_index(
        'ix_activity_stream_entries_user_event_type',
        'activity_stream_entries',
        ['user_id', 'event_type']
    )


def downgrade() -> None:
    """
    Drop activity_stream_entries table and enum.

    Rollback migration by removing table and enum type.
    """
    # Drop composite indexes
    op.drop_index('ix_activity_stream_entries_user_event_type', table_name='activity_stream_entries')
    op.drop_index('ix_activity_stream_entries_user_created', table_name='activity_stream_entries')

    # Drop single-column indexes
    op.drop_index('ix_activity_stream_entries_created_at', table_name='activity_stream_entries')
    op.drop_index('ix_activity_stream_entries_event_type', table_name='activity_stream_entries')
    op.drop_index('ix_activity_stream_entries_task_id', table_name='activity_stream_entries')
    op.drop_index('ix_activity_stream_entries_user_id', table_name='activity_stream_entries')
    op.drop_index('ix_activity_stream_entries_id', table_name='activity_stream_entries')

    # Drop table
    op.drop_table('activity_stream_entries')

    # Drop enum type
    sa.Enum(name='eventtype').drop(op.get_bind(), checkfirst=True)
