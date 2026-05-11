"""Edit step ORM model."""

import uuid

from sqlalchemy import String, Integer, Text, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import JSON as JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class EditStep(Base, TimestampMixin):
    __tablename__ = "edit_steps"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    session_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("edit_sessions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    step_order: Mapped[int] = mapped_column(Integer, nullable=False)
    operation: Mapped[str] = mapped_column(String(50), nullable=False)
    params: Mapped[dict] = mapped_column(JSONB, default=dict)
    input_url: Mapped[str] = mapped_column(String(500), nullable=True)
    output_url: Mapped[str] = mapped_column(String(500), nullable=True)
    engine: Mapped[str] = mapped_column(String(50), default="local")
    processing_time_ms: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    error_message: Mapped[str] = mapped_column(Text, nullable=True)

    # Relationships
    session = relationship("EditSession", back_populates="steps")
