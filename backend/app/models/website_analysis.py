import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, JSONType


class WebsiteAnalysis(Base):
    """Structured extraction and audit snapshot of a business website."""

    __tablename__ = "website_analyses"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="pending", nullable=False)
    extraction_method: Mapped[str] = mapped_column(String(40), default="playwright", nullable=False)
    page_title: Mapped[str | None] = mapped_column(String(500), nullable=True)
    meta_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    extracted_signals_json: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    opportunities_json: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    data_provenance: Mapped[str] = mapped_column(String(40), default="live_crawl", nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    analyzed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    business = relationship("Business", back_populates="website_analyses")
