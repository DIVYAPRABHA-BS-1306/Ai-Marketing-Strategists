import uuid

from sqlalchemy import ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, JSONType


class ContentCalendarItem(Base):
    """30-day content calendar deliverable tied to a marketing strategy."""

    __tablename__ = "content_calendar"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    strategy_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("marketing_strategies.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    day_number: Mapped[int] = mapped_column(Integer, nullable=False)
    scheduled_date: Mapped[str | None] = mapped_column(String(20), nullable=True)
    platform: Mapped[str] = mapped_column(String(60), nullable=False)
    content_format: Mapped[str] = mapped_column(String(80), nullable=False)
    topic: Mapped[str] = mapped_column(String(240), nullable=False)
    hook: Mapped[str] = mapped_column(Text, nullable=False)
    caption_brief: Mapped[str] = mapped_column(Text, nullable=False)
    cta: Mapped[str] = mapped_column(String(200), nullable=False)
    target_persona_name: Mapped[str] = mapped_column(String(140), nullable=False)
    funnel_stage: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="draft", nullable=False)
    data_provenance: Mapped[str] = mapped_column(String(40), default="ai_synthesized", nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)

    strategy = relationship("MarketingStrategy", back_populates="content_calendar_items")
