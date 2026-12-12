import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, JSONType


class CustomerPersona(Base):
    """Target customer persona created for a business."""

    __tablename__ = "customer_personas"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("businesses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    role_title: Mapped[str] = mapped_column(String(160), nullable=False)
    demographics_json: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    goals_json: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    pain_points_json: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    objections_json: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    preferred_channels_json: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    messaging_angle: Mapped[str] = mapped_column(Text, nullable=False)
    data_provenance: Mapped[str] = mapped_column(String(40), default="ai_synthesized", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    business = relationship("Business", back_populates="customer_personas")
