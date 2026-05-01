from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..services import entity_service, relation_service
from .response import ApiResponse

router = APIRouter(prefix="/api/v1/novels/{novel_id}", tags=["graph"])


@router.get("/graph")
async def get_graph(
    novel_id: str,
    scope: str = "full",
    chapter_index: int | None = None,
    db: AsyncSession = Depends(get_session),
):
    nodes = await entity_service.list_entities(db, novel_id, scope=scope, chapter_index=chapter_index)
    links = await relation_service.list_relations(db, novel_id, scope=scope, chapter_index=chapter_index)

    # Map entity id to node for link source/target resolution
    entity_map = {n["id"]: n["name"] for n in nodes}

    # Filter links to only include nodes that are in the current scope
    filtered_links = [
        {
            "id": l["id"],
            "source": l["source_id"],
            "target": l["target_id"],
            "type": l["type"],
            "sub_type": l["sub_type"],
            "strength": l["strength"],
            "label": l["sub_type"],
        }
        for l in links
        if l["source_id"] in entity_map and l["target_id"] in entity_map
    ]

    return ApiResponse(data={"nodes": nodes, "links": filtered_links})
