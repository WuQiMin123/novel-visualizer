"""分析服务：管理分析任务的生命周期"""
import asyncio
import json
import logging
from pathlib import Path

from sqlalchemy import select

from ..db import async_session_factory
from ..llm import create_llm
from ..models.novel import Novel
from ..models.chapter import Chapter
from ..models.entity import Entity
from ..models.relation import Relation
from ..models.event import Event
from ..pipeline.orchestrator import PipelineOrchestrator, PipelineProgress, Phase

logger = logging.getLogger(__name__)

# In-memory store: novel_id -> PipelineProgress
_progress_store: dict[str, PipelineProgress] = {}
_running_analyses: set[str] = set()
_analysis_lock = asyncio.Lock()


def get_progress(novel_id: str) -> PipelineProgress | None:
    return _progress_store.get(novel_id)


async def start_analysis(novel_id: str):
    """在后台启动分析管线（防重复）"""
    async with _analysis_lock:
        if novel_id in _running_analyses:
            logger.info(f"分析已在运行: {novel_id}")
            return
        _running_analyses.add(novel_id)
    asyncio.create_task(_run_analysis(novel_id))
    logger.info(f"分析任务已创建: {novel_id}")


async def _run_analysis(novel_id: str):
    """执行分析管线并持久化结果"""
    try:
        async with async_session_factory() as db:
            # 1. 读取小说
            result = await db.execute(select(Novel).where(Novel.id == novel_id))
            novel = result.scalar_one_or_none()
            if not novel:
                _update_error(novel_id, "小说不存在")
                return

            # 2. 更新状态
            novel.status = "analyzing"
            await db.commit()

            # 3. 读取文件内容
            text = _read_novel_text(novel)
            if not text:
                novel.status = "error"
                novel.error_message = "无法读取文件内容"
                await db.commit()
                _update_error(novel_id, "无法读取文件内容")
                return

            # 4. 完整管线 (含 LLM)
            llm = create_llm()
            orchestrator = PipelineOrchestrator(llm=llm)

            def on_progress(p: PipelineProgress):
                _progress_store[novel_id] = p

            orchestrator.on_progress(on_progress)
            _progress_store[novel_id] = PipelineProgress()

            result_pipeline = await orchestrator.run(text, novel_id=novel_id)

            print(f"[PIPELINE] success={result_pipeline.success}, chapters={len(result_pipeline.chapters)}, agg={result_pipeline.aggregation is not None}")
            if result_pipeline.aggregation:
                print(f"[PIPELINE] entities={len(result_pipeline.aggregation.entities)}, relations={len(result_pipeline.aggregation.relations)}, events={len(result_pipeline.aggregation.events)}")

            # 写入 DB（此时进度设为"保存中"，不直接用 orchestrator 的 completed 标记）
            _progress_store[novel_id] = PipelineProgress(
                phase=Phase.AGGREGATING, phase_progress=0.9, overall_progress=0.95,
                message="正在保存数据到数据库..."
            )

            if result_pipeline.success:
                await _save_results(db, novel, result_pipeline)
                novel.word_count = sum(ch.word_count for ch in result_pipeline.chapters)
            else:
                logger.warning(f"管线失败，使用降级数据: {result_pipeline.error}")
                _progress_store[novel_id] = PipelineProgress(
                    phase=Phase.AGGREGATING, phase_progress=0.5, overall_progress=0.15,
                    message="LLM 不可用，保存降级数据"
                )

                # 降级: 仅切分 + 预扫描
                from ..pipeline.chunker import chunk_text
                from ..pipeline.prescanner import prescan
                chapters = await asyncio.to_thread(chunk_text, text)
                scanned = await asyncio.to_thread(prescan, text, min_frequency=2)

                for ch in chapters:
                    db.add(Chapter(
                        novel_id=novel.id, index=ch.index,
                        title=ch.title, content=ch.content,
                        word_count=ch.word_count,
                    ))
                for c in scanned.candidates[:100]:
                    db.add(Entity(
                        novel_id=novel.id, name=c.name,
                        type=c.type or "character",
                        frequency=c.frequency,
                        aliases=json.dumps(c.aliases, ensure_ascii=False) if c.aliases else None,
                        chapter_indices=json.dumps([1], ensure_ascii=False),
                    ))
                novel.word_count = sum(ch.word_count for ch in chapters)

            # 5. 标记完成（等 DB 写完后才标记）
            novel.status = "ready"
            await db.commit()

            _progress_store[novel_id] = PipelineProgress(
                phase=Phase.COMPLETED, overall_progress=1.0, message="分析完成"
            )
            logger.info(f"分析完成: {novel_id}")

    except Exception as e:
        logger.exception(f"分析异常: {novel_id}")
        _update_error(novel_id, str(e))
        try:
            async with async_session_factory() as db:
                result = await db.execute(select(Novel).where(Novel.id == novel_id))
                novel = result.scalar_one_or_none()
                if novel:
                    novel.status = "error"
                    novel.error_message = str(e)
                    await db.commit()
        except Exception:
            pass

    finally:
        _running_analyses.discard(novel_id)


def _read_novel_text(novel: Novel) -> str | None:
    """读取小说文件内容"""
    if novel.file_path:
        path = Path(novel.file_path)
        if path.exists():
            return path.read_text(encoding="utf-8")
    return None


async def _save_results(db, novel: Novel, result):
    """保存管线结果到数据库"""
    # 保存章节
    for ch in result.chapters:
        db.add(Chapter(
            novel_id=novel.id,
            index=ch.index,
            title=ch.title,
            content=ch.content,
            word_count=ch.word_count,
        ))

    if not result.aggregation:
        return

    aggregation = result.aggregation

    # 保存实体
    for e in aggregation.entities:
        aliases = json.dumps(e.aliases, ensure_ascii=False) if hasattr(e, 'aliases') and e.aliases else None
        ch_indices = json.dumps(e.chapter_indices, ensure_ascii=False) if hasattr(e, 'chapter_indices') and e.chapter_indices else None
        db.add(Entity(
            novel_id=novel.id,
            name=e.name,
            type=getattr(e, 'type', 'character'),
            aliases=aliases,
            description=getattr(e, 'description', None),
            frequency=getattr(e, 'frequency', 0),
            first_chapter=getattr(e, 'first_chapter', None),
            chapter_indices=ch_indices,
        ))

    await db.flush()  # 获取实体 ID

    # 构建 name -> id 映射
    ent_result = await db.execute(
        select(Entity).where(Entity.novel_id == novel.id)
    )
    all_entities = ent_result.scalars().all()
    entity_id_map = {e.name: e.id for e in all_entities}

    # 保存关系
    for r in aggregation.relations:
        source_id = entity_id_map.get(r.source)
        target_id = entity_id_map.get(r.target)
        if not source_id or not target_id:
            continue
        db.add(Relation(
            novel_id=novel.id,
            source_id=source_id,
            target_id=target_id,
            type=r.type,
            sub_type=r.sub_type,
            strength=r.strength,
            evidence=json.dumps(r.evidence, ensure_ascii=False) if r.evidence else None,
            chapter_indices=json.dumps(r.chapter_indices, ensure_ascii=False) if r.chapter_indices else None,
        ))

    # 保存事件
    for ev in aggregation.events:
        entity_names = ev.involved_entities or []
        entity_ids = [entity_id_map.get(name) for name in entity_names if entity_id_map.get(name)]
        db.add(Event(
            novel_id=novel.id,
            title=ev.title,
            description=ev.description,
            chapter_index=ev.chapter_index,
            entity_ids=json.dumps(entity_ids, ensure_ascii=False) if entity_ids else None,
            importance=ev.importance,
            sentiment=ev.sentiment,
            event_type=ev.event_type,
        ))


def _update_error(novel_id: str, error: str):
    _progress_store[novel_id] = PipelineProgress(
        phase=Phase.FAILED, overall_progress=0, message=f"分析失败: {error}", error=error
    )
