from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.chapter import Chapter


async def list_chapters(db: AsyncSession, novel_id: str) -> list[dict]:
    result = await db.execute(
        select(Chapter)
        .where(Chapter.novel_id == novel_id)
        .order_by(Chapter.index)
    )
    chapters = result.scalars().all()
    return [_chapter_to_dict(c, include_content=False) for c in chapters]


async def get_chapter(db: AsyncSession, novel_id: str, chapter_index: int) -> dict | None:
    result = await db.execute(
        select(Chapter)
        .where(Chapter.novel_id == novel_id, Chapter.index == chapter_index)
    )
    chapter = result.scalar_one_or_none()
    return _chapter_to_dict(chapter, include_content=True) if chapter else None


def _chapter_to_dict(c: Chapter, include_content: bool = False) -> dict:
    d = {
        "index": c.index,
        "title": c.title,
        "word_count": c.word_count,
    }
    if include_content:
        d["content"] = c.content
    return d
