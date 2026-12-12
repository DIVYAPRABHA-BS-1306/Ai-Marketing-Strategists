import uuid

from sqlalchemy import Float, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, JSONType


class Campaign(Base):
    """Campaign plan and channel budget allocation for a marketing strategy."""

    __tablename__ = "campaigns"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    strategy_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("marketing_strategies.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    channel: Mapped[str] = mapped_column(String(80), nullable=False)
    funnel_stage: Mapped[str] = mapped_column(String(20), nullable=False)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    allocated_budget: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    budget_share_pct: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    estimated_kpis_json: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    data_provenance: Mapped[str] = mapped_column(
        String(40), default="estimated_benchmark", nullable=False
    )

    strategy = relationship("MarketingStrategy", back_populates="campaigns")
