import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.event import Event


async def list_events(
    db: AsyncSession,
    novel_id: str,
    scope: str = "full",
    chapter_index: int | None = None,
) -> list[dict]:
    query = select(Event).where(Event.novel_id == novel_id)
    result = await db.execute(query)
    events = result.scalars().all()

    result_list = []
    for e in events:
        if scope == "chapter" and chapter_index is not None and e.chapter_index != chapter_index:
            continue
        result_list.append(event_to_dict(e))

    return result_list


def event_to_dict(e: Event) -> dict:
    return {
        "id": e.id,
        "title": e.title,
        "description": e.description,
        "chapter_index": e.chapter_index,
        "involved_entities": _parse_json_list(e.entity_ids),
        "importance": e.importance,
        "sentiment": e.sentiment,
        "event_type": e.event_type,
    }


def _parse_json_list(value: str | None) -> list:
    if not value:
        return []
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return []
