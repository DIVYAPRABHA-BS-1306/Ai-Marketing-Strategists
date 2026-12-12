"""Add scheduled_date and metadata_json to content_calendar table

Revision ID: 0003_content_calendar_fields
Revises: 0002_competitor_details
Create Date: 2026-12-12
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0003_content_calendar_fields"
down_revision: Union[str, Sequence[str], None] = "0002_competitor_details"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

json_type = sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql")


def upgrade() -> None:
    op.add_column("content_calendar", sa.Column("scheduled_date", sa.String(length=20), nullable=True))
    op.add_column(
        "content_calendar",
        sa.Column("metadata_json", json_type, nullable=False, server_default=sa.text("'{}'")),
    )


def downgrade() -> None:
    op.drop_column("content_calendar", "metadata_json")
    op.drop_column("content_calendar", "scheduled_date")
