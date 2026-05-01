from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..services import chapter_service
from .response import ApiResponse
from .errors import NotFoundError

router = APIRouter(prefix="/api/v1/novels/{novel_id}", tags=["reading"])


@router.get("/chapters")
async def list_chapters(novel_id: str, db: AsyncSession = Depends(get_session)):
    chapters = await chapter_service.list_chapters(db, novel_id)
    return ApiResponse(data=chapters)


@router.get("/chapters/{chapter_index}")
async def get_chapter(
    novel_id: str,
    chapter_index: int,
    db: AsyncSession = Depends(get_session),
):
    chapter = await chapter_service.get_chapter(db, novel_id, chapter_index)
    if not chapter:
        raise NotFoundError(f"第 {chapter_index} 章不存在")
    return ApiResponse(data=chapter)
