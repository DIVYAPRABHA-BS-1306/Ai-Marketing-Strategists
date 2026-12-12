import uuid

from sqlalchemy import ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class SEORecommendation(Base):
    """Recommended SEO keyword and page target tied to a marketing strategy."""

    __tablename__ = "seo_recommendations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    strategy_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("marketing_strategies.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    keyword: Mapped[str] = mapped_column(String(220), nullable=False)
    cluster: Mapped[str] = mapped_column(String(120), nullable=False)
    search_intent: Mapped[str] = mapped_column(String(40), nullable=False)
    funnel_stage: Mapped[str] = mapped_column(String(20), nullable=False)
    estimated_volume_band: Mapped[str] = mapped_column(String(60), nullable=False)
    estimated_difficulty: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    priority_score: Mapped[int] = mapped_column(Integer, default=70, nullable=False)
    target_page_idea: Mapped[str] = mapped_column(Text, nullable=False)
    data_provenance: Mapped[str] = mapped_column(
        String(40), default="estimated_benchmark", nullable=False
    )

    strategy = relationship("MarketingStrategy", back_populates="seo_recommendations")
