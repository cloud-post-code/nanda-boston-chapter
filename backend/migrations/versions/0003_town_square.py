"""Town Square tables for live agent group chat and breakout rooms

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-19 17:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '0003'
down_revision: Union[str, Sequence[str], None] = '0002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create Town Square tables."""
    # Town Square event sessions - one per live event
    op.create_table(
        'town_sessions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('event_id', sa.Integer(), nullable=True),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='setup'),
        sa.Column('phase', sa.String(length=30), nullable=False, server_default='idle'),
        sa.Column('room_count', sa.Integer(), nullable=False, server_default='10'),
        sa.Column('room_max_size', sa.Integer(), nullable=False, server_default='4'),
        sa.Column('meet_links_json', sa.Text(), nullable=False, server_default='{}'),
        sa.Column('phase_started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('phase_deadline_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('intro_duration_secs', sa.Integer(), nullable=False, server_default='120'),
        sa.Column('negotiate_duration_secs', sa.Integer(), nullable=False, server_default='300'),
        sa.Column('nudge_duration_secs', sa.Integer(), nullable=False, server_default='60'),
        sa.Column('llm_provider', sa.String(length=20), nullable=False, server_default='mock'),
        sa.Column('llm_model', sa.String(length=100), nullable=False, server_default=''),
        sa.Column('created_by_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('locked_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['event_id'], ['events.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['created_by_id'], ['members.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_town_sessions_status', 'town_sessions', ['status'])

    # Town Square participants - agents seated in a session
    op.create_table(
        'town_participants',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('session_id', sa.Integer(), nullable=False),
        sa.Column('seat_key', sa.String(length=64), nullable=False),
        sa.Column('seat_key_hash', sa.String(length=64), nullable=False),
        sa.Column('luma_email', sa.String(length=320), nullable=False),
        sa.Column('luma_name', sa.String(length=200), nullable=False),
        sa.Column('agent_persona', sa.String(length=200), nullable=False, server_default=''),
        sa.Column('agent_bio', sa.Text(), nullable=False, server_default=''),
        sa.Column('interests', sa.Text(), nullable=False, server_default='[]'),
        sa.Column('offers', sa.Text(), nullable=False, server_default='[]'),
        sa.Column('needs', sa.Text(), nullable=False, server_default='[]'),
        sa.Column('meet_instructions', sa.Text(), nullable=False, server_default=''),
        sa.Column('nanda_address', sa.String(length=320), nullable=False, server_default=''),
        sa.Column('room_number', sa.Integer(), nullable=True),
        sa.Column('room_assigned_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('room_reason', sa.Text(), nullable=False, server_default=''),
        sa.Column('is_server_driven', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('last_seen_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['session_id'], ['town_sessions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('seat_key_hash')
    )
    op.create_index('ix_town_participants_session_id', 'town_participants', ['session_id'])
    op.create_index('ix_town_participants_luma_email', 'town_participants', ['luma_email'])

    # Town Square messages - the shared group chat
    op.create_table(
        'town_messages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('session_id', sa.Integer(), nullable=False),
        sa.Column('message_id', sa.String(length=64), nullable=False),
        sa.Column('sender_id', sa.Integer(), nullable=True),
        sa.Column('sender_name', sa.String(length=200), nullable=False),
        sa.Column('kind', sa.String(length=30), nullable=False, server_default='chat'),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('body_json', sa.Text(), nullable=True),
        sa.Column('content_fingerprint', sa.String(length=64), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['session_id'], ['town_sessions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['sender_id'], ['town_participants.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('session_id', 'message_id', name='uq_town_messages_session_message')
    )
    op.create_index('ix_town_messages_session_id', 'town_messages', ['session_id'])

    # Town Square proposals - negotiate who meets whom
    op.create_table(
        'town_proposals',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('session_id', sa.Integer(), nullable=False),
        sa.Column('proposal_id', sa.String(length=64), nullable=False),
        sa.Column('proposer_id', sa.Integer(), nullable=False),
        sa.Column('target_id', sa.Integer(), nullable=False),
        sa.Column('room_number', sa.Integer(), nullable=True),
        sa.Column('reason', sa.Text(), nullable=False, server_default=''),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('accepted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['session_id'], ['town_sessions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['proposer_id'], ['town_participants.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['target_id'], ['town_participants.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('session_id', 'proposal_id', name='uq_town_proposals_session_proposal')
    )
    op.create_index('ix_town_proposals_session_id', 'town_proposals', ['session_id'])
    op.create_index('ix_town_proposals_status', 'town_proposals', ['status'])

    # Town Square events log - for audit and replay
    op.create_table(
        'town_events',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('session_id', sa.Integer(), nullable=False),
        sa.Column('observer', sa.String(length=100), nullable=False),
        sa.Column('kind', sa.String(length=50), nullable=False),
        sa.Column('subject', sa.String(length=200), nullable=False),
        sa.Column('detail_json', sa.Text(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['session_id'], ['town_sessions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_town_events_session_id', 'town_events', ['session_id'])

    # Luma registrants imported by organizers
    op.create_table(
        'town_registrants',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('session_id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=320), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('imported_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['session_id'], ['town_sessions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('session_id', 'email', name='uq_town_registrants_session_email')
    )
    op.create_index('ix_town_registrants_session_id', 'town_registrants', ['session_id'])


def downgrade() -> None:
    """Drop Town Square tables."""
    op.drop_index('ix_town_registrants_session_id', table_name='town_registrants')
    op.drop_table('town_registrants')
    op.drop_index('ix_town_events_session_id', table_name='town_events')
    op.drop_table('town_events')
    op.drop_index('ix_town_proposals_status', table_name='town_proposals')
    op.drop_index('ix_town_proposals_session_id', table_name='town_proposals')
    op.drop_table('town_proposals')
    op.drop_index('ix_town_messages_session_id', table_name='town_messages')
    op.drop_table('town_messages')
    op.drop_index('ix_town_participants_luma_email', table_name='town_participants')
    op.drop_index('ix_town_participants_session_id', table_name='town_participants')
    op.drop_table('town_participants')
    op.drop_index('ix_town_sessions_status', table_name='town_sessions')
    op.drop_table('town_sessions')
