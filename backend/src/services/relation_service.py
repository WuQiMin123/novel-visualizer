import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..models.relation import Relation
from ..models.entity import Entity


async def list_relations(
    db: AsyncSession,
    novel_id: str,
    scope: str = "full",
    chapter_index: int | None = None,
) -> list[dict]:
    result = await db.execute(
        select(Relation)
        .where(Relation.novel_id == novel_id)
        .options(selectinload(Relation.source), selectinload(Relation.target))
    )
    relations = result.scalars().all()

    result_list = []
    for r in relations:
        chapters = _parse_json_list(r.chapter_indices)
        if scope == "chapter" and chapter_index is not None and chapter_index not in chapters:
            continue
        result_list.append(relation_to_dict(r))

    return result_list


def relation_to_dict(r: Relation) -> dict:
    return {
        "id": r.id,
        "source": r.source.name if r.source else r.source_id,
        "source_id": r.source_id,
        "target": r.target.name if r.target else r.target_id,
        "target_id": r.target_id,
        "type": r.type,
        "sub_type": r.sub_type,
        "strength": r.strength,
        "evidence": _parse_json(r.evidence),
        "chapter_indices": _parse_json_list(r.chapter_indices),
    }


def _parse_json(value: str | None):
    if not value:
        return None
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return value


def _parse_json_list(value: str | None) -> list:
    if not value:
        return []
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return []
