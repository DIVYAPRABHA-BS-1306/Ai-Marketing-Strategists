import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, JSONType


class MarketingStrategy(Base):
    """Comprehensive versioned marketing strategy generated for a business."""

    __tablename__ = "marketing_strategies"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="queued", nullable=False)
    current_stage: Mapped[str] = mapped_column(String(80), default="queued", nullable=False)
    progress_pct: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    generation_mode: Mapped[str] = mapped_column(String(30), default="live_ai", nullable=False)
    model_name: Mapped[str | None] = mapped_column(String(100), nullable=True)

    brand_positioning_json: Mapped[dict | None] = mapped_column(JSONType, nullable=True)
    opportunities_json: Mapped[list | dict | None] = mapped_column(JSONType, nullable=True)
    platform_strategies_json: Mapped[list | dict | None] = mapped_column(JSONType, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    business = relationship("Business", back_populates="marketing_strategies")
    content_calendar_items = relationship(
        "ContentCalendarItem", back_populates="strategy", cascade="all, delete-orphan"
    )
    seo_recommendations = relationship(
        "SEORecommendation", back_populates="strategy", cascade="all, delete-orphan"
    )
    campaigns = relationship(
        "Campaign", back_populates="strategy", cascade="all, delete-orphan"
    )
    evaluations = relationship(
        "StrategyEvaluation", back_populates="strategy", cascade="all, delete-orphan"
    )
