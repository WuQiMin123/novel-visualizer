"""
别名解析器。

负责合并跨章提取中同一实体的不同名称（如"孙悟空"="美猴王"="齐天大圣"）。

策略：
  1. 字形归一化（全角/半角、繁简转换）
  2. 同名字合并（完全相同的标准名）
  3. 别名映射（LLM 提取时标注的 aliases）
  4. Canonical 选名（最长名优先 + 频次回退）
"""

from dataclasses import dataclass, field
from collections import defaultdict


@dataclass
class EntityRecord:
    """实体聚合记录"""
    name: str
    type: str = "character"
    aliases: list[str] = field(default_factory=list)
    frequency: int = 0
    first_chapter: int | None = None
    chapter_indices: list[int] = field(default_factory=list)
    canonical: str | None = None  # 标准名称


class AliasResolver:
    """别名解析器"""

    def __init__(self):
        self._alias_map: dict[str, str] = {}  # 别名 → canonical

    def resolve(self, entities: list[EntityRecord]) -> list[EntityRecord]:
        """执行别名解析，返回聚合后的实体列表"""
        self._build_alias_map(entities)
        merged = self._merge_entities(entities)
        self._select_canonical_names(merged)
        return merged

    def _build_alias_map(self, entities: list[EntityRecord]) -> None:
        """构建别名映射表"""
        for ent in entities:
            canonical = ent.canonical or ent.name
            # 自身到自身的映射
            normalized = self._normalize(ent.name)
            self._alias_map[normalized] = canonical
            # 别名映射
            for alias in ent.aliases:
                norm_alias = self._normalize(alias)
                if norm_alias not in self._alias_map:
                    self._alias_map[norm_alias] = canonical

    def _merge_entities(self, entities: list[EntityRecord]) -> list[EntityRecord]:
        """合并同 canonical 的实体"""
        groups: dict[str, EntityRecord] = {}

        for ent in entities:
            key = self._alias_map.get(self._normalize(ent.name), ent.name)

            if key in groups:
                existing = groups[key]
                existing.frequency += ent.frequency
                existing.aliases = list(set(existing.aliases + ent.aliases))
                if ent.first_chapter is not None:
                    if existing.first_chapter is None or ent.first_chapter < existing.first_chapter:
                        existing.first_chapter = ent.first_chapter
                existing.chapter_indices = sorted(set(
                    existing.chapter_indices + ent.chapter_indices
                ))
                # 类型保留：如果冲突，取更高频的类型
                if ent.type != existing.type and ent.frequency > existing.frequency:
                    existing.type = ent.type
            else:
                groups[key] = EntityRecord(
                    name=key,
                    type=ent.type,
                    aliases=list(set(ent.aliases)),
                    frequency=ent.frequency,
                    first_chapter=ent.first_chapter,
                    chapter_indices=sorted(set(ent.chapter_indices)),
                )

        return list(groups.values())

    def _select_canonical_names(self, entities: list[EntityRecord]) -> None:
        """选择标准名称：最长名优先，频次回退"""
        for ent in entities:
            candidates = [ent.name] + ent.aliases
            # 按长度降序，同长按频次降序
            def sort_key(name: str) -> tuple:
                return (-len(name), -ent.frequency if ent.frequency else 0)
            candidates.sort(key=sort_key)
            ent.canonical = candidates[0]

    def _normalize(self, text: str) -> str:
        """字形归一化"""
        text = text.strip()
        # 全角转半角
        result = []
        for ch in text:
            code = ord(ch)
            if 0xFF01 <= code <= 0xFF5E:
                result.append(chr(code - 0xFEE0))
            elif code == 0x3000:
                result.append(" ")
            else:
                result.append(ch)
        return "".join(result)

    def get_canonical(self, name: str) -> str:
        """查询别名的标准名"""
        return self._alias_map.get(self._normalize(name), name)
