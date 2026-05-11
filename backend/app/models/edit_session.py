"""Edit session ORM model."""

import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import String, Integer, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import JSON as JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class EditSession(Base, TimestampMixin):
    __tablename__ = "edit_sessions"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), default="未命名编辑")
    original_image_url: Mapped[str] = mapped_column(String(500), nullable=False)
    current_image_url: Mapped[str] = mapped_column(String(500), nullable=True)
    conversation: Mapped[dict] = mapped_column(JSONB, default=list)
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True)
    processing_time_ms: Mapped[int] = mapped_column(Integer, default=0)
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now() + func.make_interval(0, 0, 0, 0, 24),
        nullable=False,
    )

    # Relationships
    user = relationship("User", back_populates="sessions", lazy="selectin")
    steps = relationship("EditStep", back_populates="session", lazy="selectin", order_by="EditStep.step_order")
