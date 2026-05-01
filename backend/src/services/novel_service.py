import json
import uuid
from datetime import datetime, timezone

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.novel import Novel


async def list_novels(db: AsyncSession) -> list[dict]:
    result = await db.execute(select(Novel).order_by(Novel.created_at.desc()))
    novels = result.scalars().all()
    return [_novel_to_dict(n) for n in novels]


async def get_novel(db: AsyncSession, novel_id: str) -> dict | None:
    result = await db.execute(select(Novel).where(Novel.id == novel_id))
    novel = result.scalar_one_or_none()
    return _novel_to_dict(novel) if novel else None


async def create_novel(db: AsyncSession, title: str, author: str | None = None, file_path: str | None = None, file_type: str = "txt", word_count: int = 0) -> dict:
    novel = Novel(
        id=str(uuid.uuid4()),
        title=title,
        author=author,
        file_path=file_path,
        file_type=file_type,
        word_count=word_count,
        status="pending",
    )
    db.add(novel)
    await db.commit()
    await db.refresh(novel)
    return _novel_to_dict(novel)


async def delete_novel(db: AsyncSession, novel_id: str) -> bool:
    result = await db.execute(delete(Novel).where(Novel.id == novel_id))
    await db.commit()
    return result.rowcount > 0


def _novel_to_dict(n: Novel) -> dict:
    return {
        "id": n.id,
        "title": n.title,
        "author": n.author,
        "file_path": n.file_path,
        "file_type": n.file_type,
        "word_count": n.word_count,
        "status": n.status,
        "error_message": n.error_message,
        "created_at": n.created_at.isoformat() if n.created_at else None,
        "updated_at": n.updated_at.isoformat() if n.updated_at else None,
    }
