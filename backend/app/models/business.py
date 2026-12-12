import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Business(Base):
    """A business / brand profile managed by a user."""

    __tablename__ = "businesses"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    website_url: Mapped[str] = mapped_column(String(500), nullable=False)
    industry: Mapped[str] = mapped_column(String(120), nullable=False)
    target_region: Mapped[str] = mapped_column(String(120), default="Global", nullable=False)
    monthly_budget: Mapped[float] = mapped_column(Float, default=3000.0, nullable=False)
    currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)
    primary_goal: Mapped[str] = mapped_column(Text, nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    owner = relationship("User", back_populates="businesses")
    website_analyses = relationship(
        "WebsiteAnalysis", back_populates="business", cascade="all, delete-orphan"
    )
    competitors = relationship(
        "Competitor", back_populates="business", cascade="all, delete-orphan"
    )
    customer_personas = relationship(
        "CustomerPersona", back_populates="business", cascade="all, delete-orphan"
    )
    marketing_strategies = relationship(
        "MarketingStrategy", back_populates="business", cascade="all, delete-orphan"
    )
