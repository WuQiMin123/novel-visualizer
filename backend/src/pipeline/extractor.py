"""
LLM 逐章提取模块。

使用 LLM 对小说章节进行实体、关系、事件的结构化提取。
支持单章提取和批量提取（5-10 章一批）。
包含 JSON 格式修复和异常处理。
"""

import json
import re
from dataclasses import dataclass, field, asdict
from typing import Any

from ..llm.base import LLMBase, LLMConfig, LLMMessage
from .prompts import SYSTEM_PROMPT, build_extraction_prompt


@dataclass
class ExtractedEntity:
    name: str
    type: str = "character"  # character/location/item/organization/concept
    aliases: list[str] = field(default_factory=list)


@dataclass
class ExtractedRelation:
    source: str
    target: str
    type: str = "other"  # close/hostile/other
    sub_type: str = ""
    strength: float = 0.5


@dataclass
class ExtractedEvent:
    title: str
    description: str = ""
    involved_entities: list[str] = field(default_factory=list)
    sentiment: str = "neutral"  # positive/negative/neutral
    importance: float = 0.5


@dataclass
class ExtractionResult:
    chapter_index: int
    entities: list[ExtractedEntity] = field(default_factory=list)
    relations: list[ExtractedRelation] = field(default_factory=list)
    events: list[ExtractedEvent] = field(default_factory=list)


class Extractor:
    """LLM 提取器"""

    def __init__(self, llm: LLMBase, entity_dict: list[str] | None = None):
        self.llm = llm
        self.entity_dict = entity_dict or []

    async def extract_chapter(self, chapter_index: int, chapter_text: str) -> ExtractionResult:
        """提取单章"""
        prompt = build_extraction_prompt(chapter_text, chapter_index, self.entity_dict)
        messages = [
            LLMMessage(role="system", content=SYSTEM_PROMPT),
            LLMMessage(role="user", content=prompt),
        ]
        raw = await self.llm.chat(messages)
        data = self._parse_json(raw)
        return self._to_result(chapter_index, data)

    async def extract_batch(self, chapters: list[tuple[int, str]]) -> list[ExtractionResult]:
        """批量提取多章"""
        results: list[ExtractionResult] = []
        # 每批 5 章
        batch_size = 5
        for i in range(0, len(chapters), batch_size):
            batch = chapters[i:i + batch_size]
            batch_results = await self._extract_one_batch(batch)
            results.extend(batch_results)
        return results

    async def _extract_one_batch(self, chapters: list[tuple[int, str]]) -> list[ExtractionResult]:
        """提取一批章节"""
        from .prompts import build_batch_prompt

        prompt = build_batch_prompt(chapters, self.entity_dict)
        messages = [
            LLMMessage(role="system", content=SYSTEM_PROMPT),
            LLMMessage(role="user", content=prompt),
        ]
        raw = await self.llm.chat(messages)
        data = self._parse_json(raw)
        return self._to_batch_results(chapters, data)

    def _parse_json(self, text: str) -> dict[str, Any]:
        """解析 LLM 返回的 JSON，含自动修复"""
        text = self._clean_json(text)
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            text = self._repair_json(text)
            try:
                return json.loads(text)
            except json.JSONDecodeError as e:
                raise ValueError(f"JSON 解析失败: {e}\n原文: {text[:500]}") from e

    def _clean_json(self, text: str) -> str:
        """清理 LLM 输出中的非 JSON 内容"""
        # 移除 markdown 代码块标记
        text = re.sub(r"```(?:json)?\s*", "", text)
        text = text.strip()
        # 找到第一个 { 和最后一个 }
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            text = text[start:end + 1]
        return text

    def _repair_json(self, text: str) -> str:
        """修复常见的 JSON 格式问题"""
        # 修复结尾截断：补全 ]
        if text.endswith(","):
            text = text[:-1]
        # 如果缺少最后的 ] 或 }
        if not text.endswith("}"):
            text += "}"
        # 修复属性名缺少引号
        text = re.sub(r"(?<=\{)\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:", r'"\1":', text)
        text = re.sub(r",\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:", r',"\1":', text)
        # 修复单引号为双引号（仅在 JSON 键名周围，不影响字符串内的撇号）
        # 先替换键名周围的单引号: {'key': value} -> {"key": value}
        text = re.sub(r"'([^'\"\\]+?)'\s*:", r'"\1":', text)
        return text

    def _to_result(self, chapter_index: int, data: dict) -> ExtractionResult:
        return ExtractionResult(
            chapter_index=chapter_index,
            entities=[ExtractedEntity(**e) for e in data.get("entities", [])],
            relations=[ExtractedRelation(**r) for r in data.get("relations", [])],
            events=[ExtractedEvent(**e) for e in data.get("events", [])],
        )

    def _to_batch_results(self, chapters: list[tuple[int, str]], data: dict) -> list[ExtractionResult]:
        """将批量结果按章节拆分"""
        all_entities: list[dict] = data.get("entities", [])
        all_relations: list[dict] = data.get("relations", [])
        all_events: list[dict] = data.get("events", [])

        chapter_indices = [idx for idx, _ in chapters]
        results = {idx: ExtractionResult(chapter_index=idx) for idx in chapter_indices}

        for e in all_entities:
            ci = e.pop("chapter_index", None)
            idx = ci if ci in results else chapter_indices[0]
            if idx in results:
                results[idx].entities.append(ExtractedEntity(**e))

        for r in all_relations:
            ci = r.pop("chapter_index", None)
            idx = ci if ci in results else chapter_indices[0]
            if idx in results:
                results[idx].relations.append(ExtractedRelation(**r))

        for ev in all_events:
            ci = ev.pop("chapter_index", None)
            idx = ci if ci in results else chapter_indices[0]
            if idx in results:
                results[idx].events.append(ExtractedEvent(**ev))

        return [results[idx] for idx in chapter_indices]
