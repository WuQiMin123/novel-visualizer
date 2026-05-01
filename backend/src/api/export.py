from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.responses import PlainTextResponse

from ..db import get_session
from ..services import novel_service, export_service
from .errors import NotFoundError
from .response import ApiResponse

router = APIRouter(prefix="/api/v1/novels/{novel_id}", tags=["export"])


@router.get("/export")
async def export_data(
    novel_id: str,
    format: str = Query("markdown", alias="format"),
    db: AsyncSession = Depends(get_session),
):
    novel = await novel_service.get_novel(db, novel_id)
    if not novel:
        raise NotFoundError(f"小说 {novel_id} 不存在")

    if format == "json":
        data = await export_service.export_json(db, novel_id)
        return ApiResponse(data=data)

    # Default: markdown
    md = await export_service.export_markdown(db, novel_id, novel.get("title", "未命名"))
    return PlainTextResponse(
        content=md,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{novel.get("title", "novel")}_设定集.md"'},
    )
