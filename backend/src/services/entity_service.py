import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.entity import Entity


async def list_entities(
    db: AsyncSession,
    novel_id: str,
    entity_type: str | None = None,
    scope: str = "full",
    chapter_index: int | None = None,
) -> list[dict]:
    query = select(Entity).where(Entity.novel_id == novel_id)
    if entity_type:
        query = query.where(Entity.type == entity_type)
    result = await db.execute(query)
    entities = result.scalars().all()

    result_list = []
    for e in entities:
        chapters = _parse_json_list(e.chapter_indices)
        if scope == "chapter" and chapter_index is not None and chapter_index not in chapters:
            continue
        result_list.append(entity_to_dict(e))

    result_list.sort(key=lambda x: x["frequency"], reverse=True)
    return result_list


async def get_entity(db: AsyncSession, novel_id: str, entity_id: str) -> dict | None:
    result = await db.execute(
        select(Entity).where(Entity.id == entity_id, Entity.novel_id == novel_id)
    )
    entity = result.scalar_one_or_none()
    return entity_to_dict(entity) if entity else None


async def get_entity_by_name(db: AsyncSession, novel_id: str, name: str) -> dict | None:
    result = await db.execute(
        select(Entity).where(Entity.novel_id == novel_id, Entity.name == name)
    )
    entity = result.scalar_one_or_none()
    return entity_to_dict(entity) if entity else None


def entity_to_dict(e: Entity) -> dict:
    return {
        "id": e.id,
        "name": e.name,
        "type": e.type,
        "aliases": _parse_json_list(e.aliases),
        "description": e.description,
        "frequency": e.frequency,
        "first_chapter": e.first_chapter,
        "chapter_indices": _parse_json_list(e.chapter_indices),
    }


def _parse_json_list(value: str | None) -> list:
    if not value:
        return []
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return []
