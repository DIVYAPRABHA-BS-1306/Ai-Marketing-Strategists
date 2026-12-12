"""Initial PostgreSQL schema for Autonomous AI Digital Marketing Strategist

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-11
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

json_type = sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql")


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=120), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "businesses",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "user_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("website_url", sa.String(length=500), nullable=False),
        sa.Column("industry", sa.String(length=120), nullable=False),
        sa.Column("target_region", sa.String(length=120), nullable=False),
        sa.Column("monthly_budget", sa.Float(), nullable=False),
        sa.Column("currency", sa.String(length=10), nullable=False),
        sa.Column("primary_goal", sa.Text(), nullable=False),
        sa.Column("is_demo", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_businesses_user_id", "businesses", ["user_id"])

    op.create_table(
        "website_analyses",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "business_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("businesses.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("url", sa.String(length=500), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("extraction_method", sa.String(length=40), nullable=False),
        sa.Column("page_title", sa.String(length=500), nullable=True),
        sa.Column("meta_description", sa.Text(), nullable=True),
        sa.Column("extracted_signals_json", json_type, nullable=False),
        sa.Column("opportunities_json", json_type, nullable=False),
        sa.Column("data_provenance", sa.String(length=40), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("analyzed_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_website_analyses_business_id", "website_analyses", ["business_id"])

    op.create_table(
        "competitors",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "business_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("businesses.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("website_url", sa.String(length=500), nullable=False),
        sa.Column("positioning", sa.Text(), nullable=False),
        sa.Column("strengths_json", json_type, nullable=False),
        sa.Column("weaknesses_json", json_type, nullable=False),
        sa.Column("differentiation_gap", sa.Text(), nullable=False),
        sa.Column("threat_score", sa.Integer(), nullable=False),
        sa.Column("crawl_status", sa.String(length=40), nullable=False),
        sa.Column("data_provenance", sa.String(length=40), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_competitors_business_id", "competitors", ["business_id"])

    op.create_table(
        "customer_personas",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "business_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("businesses.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=140), nullable=False),
        sa.Column("role_title", sa.String(length=160), nullable=False),
        sa.Column("demographics_json", json_type, nullable=False),
        sa.Column("goals_json", json_type, nullable=False),
        sa.Column("pain_points_json", json_type, nullable=False),
        sa.Column("objections_json", json_type, nullable=False),
        sa.Column("preferred_channels_json", json_type, nullable=False),
        sa.Column("messaging_angle", sa.Text(), nullable=False),
        sa.Column("data_provenance", sa.String(length=40), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_customer_personas_business_id", "customer_personas", ["business_id"])

    op.create_table(
        "marketing_strategies",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "business_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("businesses.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("current_stage", sa.String(length=80), nullable=False),
        sa.Column("progress_pct", sa.Integer(), nullable=False),
        sa.Column("generation_mode", sa.String(length=30), nullable=False),
        sa.Column("model_name", sa.String(length=100), nullable=True),
        sa.Column("brand_positioning_json", json_type, nullable=True),
        sa.Column("opportunities_json", json_type, nullable=True),
        sa.Column("platform_strategies_json", json_type, nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_marketing_strategies_business_id", "marketing_strategies", ["business_id"])

    op.create_table(
        "content_calendar",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "strategy_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("marketing_strategies.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("day_number", sa.Integer(), nullable=False),
        sa.Column("platform", sa.String(length=60), nullable=False),
        sa.Column("content_format", sa.String(length=80), nullable=False),
        sa.Column("topic", sa.String(length=240), nullable=False),
        sa.Column("hook", sa.Text(), nullable=False),
        sa.Column("caption_brief", sa.Text(), nullable=False),
        sa.Column("cta", sa.String(length=200), nullable=False),
        sa.Column("target_persona_name", sa.String(length=140), nullable=False),
        sa.Column("funnel_stage", sa.String(length=20), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("data_provenance", sa.String(length=40), nullable=False),
    )
    op.create_index("ix_content_calendar_strategy_id", "content_calendar", ["strategy_id"])

    op.create_table(
        "seo_recommendations",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "strategy_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("marketing_strategies.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("keyword", sa.String(length=220), nullable=False),
        sa.Column("cluster", sa.String(length=120), nullable=False),
        sa.Column("search_intent", sa.String(length=40), nullable=False),
        sa.Column("funnel_stage", sa.String(length=20), nullable=False),
        sa.Column("estimated_volume_band", sa.String(length=60), nullable=False),
        sa.Column("estimated_difficulty", sa.Integer(), nullable=False),
        sa.Column("priority_score", sa.Integer(), nullable=False),
        sa.Column("target_page_idea", sa.Text(), nullable=False),
        sa.Column("data_provenance", sa.String(length=40), nullable=False),
    )
    op.create_index("ix_seo_recommendations_strategy_id", "seo_recommendations", ["strategy_id"])

    op.create_table(
        "campaigns",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "strategy_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("marketing_strategies.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("channel", sa.String(length=80), nullable=False),
        sa.Column("funnel_stage", sa.String(length=20), nullable=False),
        sa.Column("objective", sa.Text(), nullable=False),
        sa.Column("allocated_budget", sa.Float(), nullable=False),
        sa.Column("budget_share_pct", sa.Float(), nullable=False),
        sa.Column("estimated_kpis_json", json_type, nullable=False),
        sa.Column("data_provenance", sa.String(length=40), nullable=False),
    )
    op.create_index("ix_campaigns_strategy_id", "campaigns", ["strategy_id"])

    op.create_table(
        "strategy_evaluations",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "strategy_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("marketing_strategies.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("overall_score", sa.Float(), nullable=False),
        sa.Column("dimension_scores_json", json_type, nullable=False),
        sa.Column("strengths_json", json_type, nullable=False),
        sa.Column("gaps_json", json_type, nullable=False),
        sa.Column("recommendations_json", json_type, nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("data_provenance", sa.String(length=40), nullable=False),
        sa.Column("evaluated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_strategy_evaluations_strategy_id", "strategy_evaluations", ["strategy_id"])


def downgrade() -> None:
    op.drop_index("ix_strategy_evaluations_strategy_id", table_name="strategy_evaluations")
    op.drop_table("strategy_evaluations")
    op.drop_index("ix_campaigns_strategy_id", table_name="campaigns")
    op.drop_table("campaigns")
    op.drop_index("ix_seo_recommendations_strategy_id", table_name="seo_recommendations")
    op.drop_table("seo_recommendations")
    op.drop_index("ix_content_calendar_strategy_id", table_name="content_calendar")
    op.drop_table("content_calendar")
    op.drop_index("ix_marketing_strategies_business_id", table_name="marketing_strategies")
    op.drop_table("marketing_strategies")
    op.drop_index("ix_customer_personas_business_id", table_name="customer_personas")
    op.drop_table("customer_personas")
    op.drop_index("ix_competitors_business_id", table_name="competitors")
    op.drop_table("competitors")
    op.drop_index("ix_website_analyses_business_id", table_name="website_analyses")
    op.drop_table("website_analyses")
    op.drop_index("ix_businesses_user_id", table_name="businesses")
    op.drop_table("businesses")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
