import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Integer, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Event(Base):
    __tablename__ = "events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    novel_id: Mapped[str] = mapped_column(String(36), ForeignKey("novels.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    chapter_index: Mapped[int | None] = mapped_column(Integer)
    start_paragraph: Mapped[int | None] = mapped_column(Integer)
    end_paragraph: Mapped[int | None] = mapped_column(Integer)
    entity_ids: Mapped[str | None] = mapped_column(Text)  # JSON list
    importance: Mapped[float] = mapped_column(Float, default=0.5)
    sentiment: Mapped[str | None] = mapped_column(String(20))  # positive / negative / neutral
    event_type: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    novel = relationship("Novel", back_populates="events")
