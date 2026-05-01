from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..services import analysis_service, novel_service
from .errors import NotFoundError
from .response import ApiResponse

router = APIRouter(prefix="/api/v1/novels/{novel_id}", tags=["analysis"])


@router.post("/analyze")
async def start_analysis(
    novel_id: str,
    db: AsyncSession = Depends(get_session),
):
    novel = await novel_service.get_novel(db, novel_id)
    if not novel:
        raise NotFoundError(f"小说 {novel_id} 不存在")
    if novel.get("status") in ("analyzing", "ready"):
        return ApiResponse(message=f"小说状态: {novel.get('status')}")

    await analysis_service.start_analysis(novel_id)
    return ApiResponse(message="分析已启动")


@router.post("/analyze/pause")
async def pause_analysis(novel_id: str):
    # Pause/resume not implemented yet in the async task management
    return ApiResponse(message="待实现")


@router.get("/analyze/progress")
async def get_analysis_progress(novel_id: str):
    progress = analysis_service.get_progress(novel_id)
    if not progress:
        return ApiResponse(data={"progress": 0, "phase": "idle"})
    return ApiResponse(data={
        "progress": round(progress.overall_progress * 100, 1),
        "phase": progress.phase.value,
        "message": progress.message,
    })
