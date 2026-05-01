from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..services import entity_service
from .response import ApiResponse

router = APIRouter(prefix="/api/v1/novels/{novel_id}", tags=["map"])


@router.get("/map")
async def get_map(
    novel_id: str,
    scope: str = "full",
    chapter_index: int | None = None,
    db: AsyncSession = Depends(get_session),
):
    locations = await entity_service.list_entities(
        db, novel_id, entity_type="location", scope=scope, chapter_index=chapter_index,
    )
    return ApiResponse(data={"locations": locations})
