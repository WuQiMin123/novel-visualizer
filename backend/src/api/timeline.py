from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..services import event_service
from .response import ApiResponse

router = APIRouter(prefix="/api/v1/novels/{novel_id}", tags=["timeline"])


@router.get("/timeline")
async def get_timeline(
    novel_id: str,
    scope: str = "full",
    chapter_index: int | None = None,
    db: AsyncSession = Depends(get_session),
):
    events = await event_service.list_events(db, novel_id, scope=scope, chapter_index=chapter_index)
    return ApiResponse(data={"events": events})
