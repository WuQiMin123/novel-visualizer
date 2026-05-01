import json

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select, delete as sa_delete
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..models.entity import Entity
from ..models.relation import Relation
from ..models.event import Event
from ..services import entity_service, relation_service
from .errors import NotFoundError
from .response import ApiResponse

router = APIRouter(prefix="/api/v1/novels/{novel_id}", tags=["edit"])


# --- Entity update ---

class EntityUpdate(BaseModel):
    name: str | None = None
    type: str | None = None
    description: str | None = None
    aliases: list[str] | None = None


@router.put("/entities/{entity_id}")
async def update_entity(
    novel_id: str,
    entity_id: str,
    body: EntityUpdate,
    db: AsyncSession = Depends(get_session),
):
    result = await db.execute(
        select(Entity).where(Entity.id == entity_id, Entity.novel_id == novel_id)
    )
    entity = result.scalar_one_or_none()
    if not entity:
        raise NotFoundError(f"实体 {entity_id} 不存在")

    if body.name is not None:
        entity.name = body.name
    if body.type is not None:
        entity.type = body.type
    if body.description is not None:
        entity.description = body.description
    if body.aliases is not None:
        entity.aliases = json.dumps(body.aliases, ensure_ascii=False)

    await db.commit()
    await db.refresh(entity)
    return ApiResponse(data=entity_service.entity_to_dict(entity))


@router.delete("/entities/{entity_id}")
async def delete_entity(
    novel_id: str,
    entity_id: str,
    db: AsyncSession = Depends(get_session),
):
    result = await db.execute(
        select(Entity).where(Entity.id == entity_id, Entity.novel_id == novel_id)
    )
    entity = result.scalar_one_or_none()
    if not entity:
        raise NotFoundError(f"实体 {entity_id} 不存在")

    await db.delete(entity)
    # Also delete related relations
    await db.execute(
        sa_delete(Relation).where(
            Relation.novel_id == novel_id,
            (Relation.source_id == entity_id) | (Relation.target_id == entity_id),
        )
    )
    await db.commit()
    return ApiResponse(message="删除成功")


# --- Relation update ---

class RelationUpdate(BaseModel):
    type: str | None = None
    sub_type: str | None = None
    strength: float | None = None


@router.put("/relations/{relation_id}")
async def update_relation(
    novel_id: str,
    relation_id: str,
    body: RelationUpdate,
    db: AsyncSession = Depends(get_session),
):
    result = await db.execute(
        select(Relation).where(Relation.id == relation_id, Relation.novel_id == novel_id)
    )
    rel = result.scalar_one_or_none()
    if not rel:
        raise NotFoundError(f"关系 {relation_id} 不存在")

    if body.type is not None:
        rel.type = body.type
    if body.sub_type is not None:
        rel.sub_type = body.sub_type
    if body.strength is not None:
        rel.strength = body.strength

    await db.commit()
    await db.refresh(rel)
    return ApiResponse(data=relation_service.relation_to_dict(rel))


@router.delete("/relations/{relation_id}")
async def delete_relation(
    novel_id: str,
    relation_id: str,
    db: AsyncSession = Depends(get_session),
):
    result = await db.execute(
        select(Relation).where(Relation.id == relation_id, Relation.novel_id == novel_id)
    )
    rel = result.scalar_one_or_none()
    if not rel:
        raise NotFoundError(f"关系 {relation_id} 不存在")

    await db.delete(rel)
    await db.commit()
    return ApiResponse(message="删除成功")


# --- Event update ---

class EventUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    sentiment: str | None = None
    importance: float | None = None


@router.put("/events/{event_id}")
async def update_event(
    novel_id: str,
    event_id: str,
    body: EventUpdate,
    db: AsyncSession = Depends(get_session),
):
    result = await db.execute(
        select(Event).where(Event.id == event_id, Event.novel_id == novel_id)
    )
    event = result.scalar_one_or_none()
    if not event:
        raise NotFoundError(f"事件 {event_id} 不存在")

    if body.title is not None:
        event.title = body.title
    if body.description is not None:
        event.description = body.description
    if body.sentiment is not None:
        event.sentiment = body.sentiment
    if body.importance is not None:
        event.importance = body.importance

    await db.commit()
    await db.refresh(event)

    from ..services.event_service import event_to_dict
    return ApiResponse(data=event_to_dict(event))


@router.delete("/events/{event_id}")
async def delete_event(
    novel_id: str,
    event_id: str,
    db: AsyncSession = Depends(get_session),
):
    result = await db.execute(
        select(Event).where(Event.id == event_id, Event.novel_id == novel_id)
    )
    event = result.scalar_one_or_none()
    if not event:
        raise NotFoundError(f"事件 {event_id} 不存在")

    await db.delete(event)
    await db.commit()
    return ApiResponse(message="删除成功")
