import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Integer, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Entity(Base):
    __tablename__ = "entities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    novel_id: Mapped[str] = mapped_column(String(36), ForeignKey("novels.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)  # character/location/item/organization/concept
    aliases: Mapped[str | None] = mapped_column(Text)  # JSON list
    description: Mapped[str | None] = mapped_column(Text)
    frequency: Mapped[int] = mapped_column(Integer, default=0)
    first_chapter: Mapped[int | None] = mapped_column(Integer)
    chapter_indices: Mapped[str | None] = mapped_column(Text)  # JSON list, all chapters where this entity appears
    metadata_json: Mapped[str | None] = mapped_column("metadata", Text)  # JSON
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    novel = relationship("Novel", back_populates="entities")
    relations_from = relationship("Relation", foreign_keys="Relation.source_id", back_populates="source", cascade="all, delete-orphan")
    relations_to = relationship("Relation", foreign_keys="Relation.target_id", back_populates="target", cascade="all, delete-orphan")
