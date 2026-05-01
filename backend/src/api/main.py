from contextlib import asynccontextmanager
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 加载 .env 文件
_env_file = Path(__file__).resolve().parent.parent.parent / ".env"
if _env_file.exists():
    for line in _env_file.read_text("utf-8").strip().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        if key not in os.environ:
            os.environ[key] = val

from . import novel, analysis, entity, graph, map, timeline, reading, qa, export, edit
from .errors import global_exception_handler
from ..db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="NovelVis API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(novel.router)
app.include_router(analysis.router)
app.include_router(entity.router)
app.include_router(graph.router)
app.include_router(map.router)
app.include_router(timeline.router)
app.include_router(reading.router)
app.include_router(qa.router)
app.include_router(export.router)
app.include_router(edit.router)

app.add_exception_handler(Exception, global_exception_handler)


@app.get("/health")
async def health():
    return {"status": "ok"}
