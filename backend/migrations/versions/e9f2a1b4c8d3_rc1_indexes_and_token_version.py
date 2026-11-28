"""Add RC 1.0 performance indexes and user token_version for JWT revocation.

Revision ID: e9f2a1b4c8d3
Revises: d7a4e8c31f09
Create Date: 2026-11-28
"""

import sqlalchemy as sa
from alembic import op

revision = "e9f2a1b4c8d3"
down_revision = "d7a4e8c31f09"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "users",
        sa.Column("token_version", sa.Integer(), nullable=False, server_default="0"),
    )
    op.create_index(
        "ix_bookings_student_created",
        "bookings",
        ["student_id", sa.text("created_at DESC"), sa.text("id DESC")],
    )
    op.create_index(
        "ix_users_monitors_offering_name",
        "users",
        ["offering_id", "name"],
        postgresql_where=sa.text("role = 'monitor'"),
    )
    op.create_index(
        "ix_slots_active_date_start",
        "slots",
        ["date", "start_time", "id"],
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.create_index(
        "ix_slots_created_by",
        "slots",
        ["created_by"],
        postgresql_where=sa.text("created_by IS NOT NULL"),
    )


def downgrade():
    op.drop_index("ix_slots_created_by", table_name="slots")
    op.drop_index("ix_slots_active_date_start", table_name="slots")
    op.drop_index("ix_users_monitors_offering_name", table_name="users")
    op.drop_index("ix_bookings_student_created", table_name="bookings")
    op.drop_column("users", "token_version")
