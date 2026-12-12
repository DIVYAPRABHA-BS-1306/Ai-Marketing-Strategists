import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, JSONType


class Competitor(Base):
    """Discovered or user-supplied competitor benchmarked for a business."""

    __tablename__ = "competitors"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    website_url: Mapped[str] = mapped_column(String(500), nullable=False)
    positioning: Mapped[str] = mapped_column(Text, nullable=False)
    strengths_json: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    weaknesses_json: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    differentiation_gap: Mapped[str] = mapped_column(Text, nullable=False)
    threat_score: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    crawl_status: Mapped[str] = mapped_column(String(40), default="not_crawled", nullable=False)
    data_provenance: Mapped[str] = mapped_column(String(40), default="ai_synthesized", nullable=False)
    details_json: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    business = relationship("Business", back_populates="competitors")
