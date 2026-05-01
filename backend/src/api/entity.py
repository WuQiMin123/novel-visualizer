from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..services import entity_service
from .response import ApiResponse
from .errors import NotFoundError

router = APIRouter(prefix="/api/v1/novels/{novel_id}", tags=["entities"])


@router.get("/entities")
async def list_entities(
    novel_id: str,
    type: str | None = Query(None, alias="type"),
    scope: str = "full",
    chapter_index: int | None = None,
    db: AsyncSession = Depends(get_session),
):
    entities = await entity_service.list_entities(
        db, novel_id, entity_type=type, scope=scope, chapter_index=chapter_index,
    )
    return ApiResponse(data=entities)


@router.get("/entities/{entity_id}")
async def get_entity(
    novel_id: str,
    entity_id: str,
    db: AsyncSession = Depends(get_session),
):
    entity = await entity_service.get_entity(db, novel_id, entity_id)
    if not entity:
        raise NotFoundError(f"实体 {entity_id} 不存在")
    return ApiResponse(data=entity)
