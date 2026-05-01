"""
分析管线编排器。

管理完整分析流程：
  Phase 0: 章节切分 → Phase 1: 实体预扫描 → Phase 2: LLM 提取
  → Phase 3: 跨章聚合 → Phase 4: 数据校验

支持进度上报、暂停/恢复、异步执行、失败重试。
"""

import asyncio
import logging
from enum import Enum
from dataclasses import dataclass, field
from typing import Any, Callable

from ..llm.base import LLMBase
from .chunker import chunk_text, ChapterInfo
from .prescanner import prescan
from .extractor import Extractor, ExtractionResult
from .aggregator import Aggregator, AggregationResult
from .validator import Validator

logger = logging.getLogger(__name__)


class Phase(Enum):
    IDLE = "idle"
    CHUNKING = "chunking"        # Phase 0
    PRESCANNING = "prescanning"  # Phase 1
    EXTRACTING = "extracting"    # Phase 2
    AGGREGATING = "aggregating"  # Phase 3
    VALIDATING = "validating"    # Phase 4
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


PHASE_WEIGHTS = {
    Phase.CHUNKING: 0.05,
    Phase.PRESCANNING: 0.10,
    Phase.EXTRACTING: 0.60,
    Phase.AGGREGATING: 0.15,
    Phase.VALIDATING: 0.10,
}


@dataclass
class PipelineProgress:
    phase: Phase = Phase.IDLE
    phase_progress: float = 0.0  # 当前阶段内进度 0~1
    overall_progress: float = 0.0  # 总体进度 0~1
    phase_name: str = ""
    message: str = ""
    error: str | None = None


@dataclass
class PipelineResult:
    success: bool
    chapters: list[ChapterInfo] = field(default_factory=list)
    aggregation: AggregationResult | None = None
    error: str | None = None


ProgressCallback = Callable[[PipelineProgress], None]


class PipelineOrchestrator:
    """分析管线编排器"""

    def __init__(self, llm: LLMBase | None = None):
        self.llm = llm
        self._progress = PipelineProgress()
        self._paused = asyncio.Event()
        self._paused.set()  # 默认不暂停
        self._cancelled = False
        self._progress_callbacks: list[ProgressCallback] = []

    def on_progress(self, callback: ProgressCallback) -> None:
        self._progress_callbacks.append(callback)

    def _notify_progress(self) -> None:
        for cb in self._progress_callbacks:
            try:
                cb(self._progress)
            except Exception as e:
                logger.warning(f"进度回调异常: {e}")

    def _update_progress(self, phase: Phase, phase_progress: float, message: str = "") -> None:
        self._progress.phase = phase
        self._progress.phase_progress = phase_progress
        self._progress.phase_name = phase.value
        self._progress.message = message

        # 计算总体进度
        total = 0.0
        for p, w in PHASE_WEIGHTS.items():
            if p == phase:
                total += w * phase_progress
                break
            total += w
        self._progress.overall_progress = min(total, 1.0)

        self._notify_progress()

    async def _check_paused(self) -> None:
        await self._paused.wait()
        if self._cancelled:
            raise asyncio.CancelledError("管线已取消")

    async def run(self, text: str, novel_id: str = "") -> PipelineResult:
        """执行完整分析管线"""
        self._cancelled = False
        self._paused.set()

        try:
            # Phase 0: 章节切分
            self._update_progress(Phase.CHUNKING, 0, "正在切分章节...")
            chapters = await asyncio.to_thread(chunk_text, text)
            await self._check_paused()
            self._update_progress(Phase.CHUNKING, 1.0,
                                  f"章节切分完成: {len(chapters)} 章")

            if not chapters:
                return PipelineResult(success=False, error="章节切分为空")

            # Phase 1: 实体预扫描
            self._update_progress(Phase.PRESCANNING, 0, "正在预扫描实体...")
            scanned = await asyncio.to_thread(prescan, text, min_frequency=3)
            entity_dict = [c.name for c in scanned.candidates[:100]]
            await self._check_paused()
            self._update_progress(Phase.PRESCANNING, 1.0,
                                  f"预扫描完成: {scanned.unique_candidates} 个候选实体")

            # Phase 2: LLM 逐章提取
            self._update_progress(Phase.EXTRACTING, 0, "正在逐章提取...")
            extraction_results = await self._extract_all_chapters(chapters, entity_dict)
            await self._check_paused()

            # Phase 3: 跨章聚合
            self._update_progress(Phase.AGGREGATING, 0, "正在聚合跨章数据...")
            aggregator = Aggregator()
            aggregation = await asyncio.to_thread(aggregator.aggregate, extraction_results)
            await self._check_paused()
            self._update_progress(Phase.AGGREGATING, 1.0,
                                  f"聚合完成: {len(aggregation.entities)} 实体, "
                                  f"{len(aggregation.relations)} 关系, {len(aggregation.events)} 事件")

            # Phase 4: 数据校验
            self._update_progress(Phase.VALIDATING, 0, "正在校验数据...")
            validator = Validator()
            entities_dict = [
                {"name": e.name, "type": e.type}
                for e in aggregation.entities
            ]
            relations_dict = [
                {"source": r.source, "target": r.target, "type": r.type}
                for r in aggregation.relations
            ]
            validation = await asyncio.to_thread(
                validator.validate, entities_dict, relations_dict
            )
            await self._check_paused()
            self._update_progress(Phase.VALIDATING, 1.0,
                                  f"校验完成: {validation.summary['total']} 个问题")

            # 完成
            self._progress.phase = Phase.COMPLETED
            self._progress.overall_progress = 1.0
            self._progress.message = "分析完成"
            self._notify_progress()

            return PipelineResult(
                success=True,
                chapters=chapters,
                aggregation=aggregation,
            )

        except asyncio.CancelledError:
            self._progress.phase = Phase.FAILED
            self._progress.message = "管线已取消"
            self._notify_progress()
            return PipelineResult(success=False, error="管线已取消")

        except Exception as e:
            logger.exception("分析管线异常")
            self._progress.phase = Phase.FAILED
            self._progress.error = str(e)
            self._progress.message = f"分析失败: {e}"
            self._notify_progress()
            return PipelineResult(success=False, error=str(e))

    async def _extract_all_chapters(
        self, chapters: list[ChapterInfo], entity_dict: list[str]
    ) -> list[ExtractionResult]:
        """逐章（或分批）执行 LLM 提取"""
        if not self.llm:
            raise ValueError("LLM 未配置")

        extractor = Extractor(self.llm, entity_dict=entity_dict)
        results: list[ExtractionResult] = []
        total = len(chapters)

        # 分批处理（每批 3 章）
        batch_size = 3
        for i in range(0, total, batch_size):
            await self._check_paused()

            batch = chapters[i:i + batch_size]
            raw_batch = [(ch.index, ch.content) for ch in batch]

            batch_results = await extractor.extract_batch(raw_batch)
            results.extend(batch_results)

            progress = (i + len(batch)) / total
            self._update_progress(
                Phase.EXTRACTING, progress,
                f"提取中: {min(i + len(batch), total)}/{total} 章"
            )

        return results

    async def pause(self) -> None:
        """暂停管线"""
        self._paused.clear()
        self._progress.phase = Phase.PAUSED
        self._progress.message = "已暂停"
        self._notify_progress()

    async def resume(self) -> None:
        """恢复管线"""
        self._paused.set()
        self._progress.message = "已恢复"
        self._notify_progress()

    async def cancel(self) -> None:
        """取消管线"""
        self._cancelled = True
        self._paused.set()

    @property
    def progress(self) -> PipelineProgress:
        return self._progress

    @property
    def is_running(self) -> bool:
        return self._progress.phase in (
            Phase.CHUNKING, Phase.PRESCANNING,
            Phase.EXTRACTING, Phase.AGGREGATING, Phase.VALIDATING,
        )

    @property
    def is_paused(self) -> bool:
        return not self._paused.is_set()
