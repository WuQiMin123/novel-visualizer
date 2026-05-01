from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..services.qa_service import ask_question
from .response import ApiResponse

router = APIRouter(prefix="/api/v1/novels/{novel_id}", tags=["qa"])


class QARequest(BaseModel):
    question: str
    model: str | None = None


@router.post("/qa")
async def qa(
    novel_id: str,
    req: QARequest,
    db: AsyncSession = Depends(get_session),
):
    result = await ask_question(db, novel_id, req.question, req.model)
    return ApiResponse(data=result)
