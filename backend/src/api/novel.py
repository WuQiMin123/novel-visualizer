import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session, DATA_DIR
from ..services import novel_service
from .response import ApiResponse
from .errors import NotFoundError

router = APIRouter(prefix="/api/v1/novels", tags=["novels"])

MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
ALLOWED_EXTENSIONS = {".txt", ".md"}


@router.get("")
async def list_novels(db: AsyncSession = Depends(get_session)):
    novels = await novel_service.list_novels(db)
    return ApiResponse(data=novels)


@router.post("")
async def create_novel(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_session),
):
    filename = file.filename or "unnamed.txt"
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported format {ext}, only {', '.join(ALLOWED_EXTENSIONS)} allowed")

    title = Path(filename).stem

    content_bytes = await file.read()
    if len(content_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large, max 50MB")

    try:
        text = content_bytes.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File encoding is not UTF-8")

    novel_id = str(uuid.uuid4())
    novel_dir = DATA_DIR / novel_id
    novel_dir.mkdir(parents=True, exist_ok=True)
    file_path = novel_dir / filename
    file_path.write_bytes(content_bytes)

    word_count = len(text.replace(" ", "").replace("\n", ""))
    novel = await novel_service.create_novel(
        db,
        title=title,
        author="",
        file_path=str(file_path),
        file_type=ext.lstrip("."),
        word_count=word_count,
    )
    return ApiResponse(data=novel)


@router.get("/{novel_id}")
async def get_novel(novel_id: str, db: AsyncSession = Depends(get_session)):
    novel = await novel_service.get_novel(db, novel_id)
    if not novel:
        raise NotFoundError(f"Novel {novel_id} not found")
    return ApiResponse(data=novel)


@router.delete("/{novel_id}")
async def delete_novel(novel_id: str, db: AsyncSession = Depends(get_session)):
    deleted = await novel_service.delete_novel(db, novel_id)
    if not deleted:
        raise NotFoundError(f"Novel {novel_id} not found")
    novel_dir = DATA_DIR / novel_id
    if novel_dir.exists():
        import shutil
        shutil.rmtree(novel_dir)
    return ApiResponse(message="Deleted")
