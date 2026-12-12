import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, JSONType


class StrategyEvaluation(Base):
    """Rubric-based AI evaluation and recommendations for a marketing strategy."""

    __tablename__ = "strategy_evaluations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    strategy_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("marketing_strategies.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    overall_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    dimension_scores_json: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    strengths_json: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    gaps_json: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    recommendations_json: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    data_provenance: Mapped[str] = mapped_column(String(40), default="ai_synthesized", nullable=False)
    evaluated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    strategy = relationship("MarketingStrategy", back_populates="evaluations")
