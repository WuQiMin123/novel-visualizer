import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Integer, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Novel(Base):
    __tablename__ = "novels"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    author: Mapped[str | None] = mapped_column(String(255))
    file_path: Mapped[str | None] = mapped_column(String(500))
    file_type: Mapped[str] = mapped_column(String(10), nullable=False)  # txt / md
    word_count: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")  # pending / analyzing / ready / error
    error_message: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    chapters = relationship("Chapter", back_populates="novel", cascade="all, delete-orphan")
    entities = relationship("Entity", back_populates="novel", cascade="all, delete-orphan")
    relations = relationship("Relation", back_populates="novel", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="novel", cascade="all, delete-orphan")
