"""
跨章聚合模块。

整合逐章提取结果：别名合并 → 关系融合 → 事件去重 → 冲突检测。
"""

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Any

from .alias_resolver import AliasResolver, EntityRecord
from .relation_fuser import RelationFuser, RelationRecord


@dataclass
class AggregatedEvent:
    title: str
    description: str = ""
    chapter_index: int | None = None
    involved_entities: list[str] = field(default_factory=list)
    sentiment: str = "neutral"
    importance: float = 0.5
    event_type: str = ""


@dataclass
class ConflictInfo:
    type: str  # entity_type / relation_type / alias
    description: str
    entities: list[str] = field(default_factory=list)


@dataclass
class AggregationResult:
    entities: list[EntityRecord]
    relations: list[RelationRecord]
    events: list[AggregatedEvent]
    conflicts: list[ConflictInfo] = field(default_factory=list)


class Aggregator:
    """跨章聚合器"""

    def __init__(self):
        self.alias_resolver = AliasResolver()
        self.relation_fuser = RelationFuser()

    def aggregate(self, chapter_results: list[Any]) -> AggregationResult:
        """聚合多章提取结果"""
        # 收集所有原始数据（带类型冲突检测）
        raw_entities, conflicts = self._collect_entities(chapter_results)
        raw_relations = self._collect_relations(chapter_results)
        raw_events = self._collect_events(chapter_results)

        # 1. 别名解析与实体合并
        resolved_entities = self.alias_resolver.resolve(raw_entities)
        entity_map = {e.canonical or e.name: e for e in resolved_entities}

        # 2. 关系标准化（用 canonical 名称替换）
        normalized_relations = self._normalize_relations(raw_relations, entity_map)

        # 3. 关系融合
        fused_relations = self.relation_fuser.fuse(normalized_relations)
        fused_relations = self.relation_fuser.deduplicate_undirected(fused_relations)

        # 4. 事件去重与标准化
        aggregated_events = self._aggregate_events(raw_events, entity_map)

        # 5. 更多冲突检测
        conflicts += self._detect_conflicts(resolved_entities, fused_relations)

        return AggregationResult(
            entities=resolved_entities,
            relations=fused_relations,
            events=aggregated_events,
            conflicts=conflicts,
        )

    def _collect_entities(self, chapter_results: list[Any]) -> tuple[list[EntityRecord], list[ConflictInfo]]:
        """从各章结果中收集实体（按名聚合），同时检测类型冲突"""
        name_groups: dict[str, list[dict]] = {}
        conflicts: list[ConflictInfo] = []

        for result in chapter_results:
            ci = getattr(result, "chapter_index", None)
            for e in getattr(result, "entities", []):
                if e.name not in name_groups:
                    name_groups[e.name] = []
                name_groups[e.name].append({
                    "type": e.type,
                    "aliases": list(getattr(e, "aliases", [])),
                    "chapter": ci,
                })

        records: list[EntityRecord] = []
        for name, appearances in name_groups.items():
            types = {a["type"] for a in appearances}
            if len(types) > 1:
                conflicts.append(ConflictInfo(
                    type="entity_type",
                    description=f"实体 '{name}' 在不同章节中有不同分类: {types}",
                    entities=[name],
                ))

            type_counts = Counter(a["type"] for a in appearances)
            dominant_type = type_counts.most_common(1)[0][0]

            all_aliases: list[str] = []
            chapters: list[int] = []
            for a in appearances:
                all_aliases.extend(a["aliases"])
                if a["chapter"] is not None:
                    chapters.append(a["chapter"])

            records.append(EntityRecord(
                name=name,
                type=dominant_type,
                aliases=list(set(all_aliases)),
                frequency=len(appearances),
                first_chapter=min(chapters) if chapters else None,
                chapter_indices=sorted(set(chapters)),
            ))

        return records, conflicts

    def _collect_relations(self, chapter_results: list[Any]) -> list[RelationRecord]:
        """从各章结果中收集关系"""
        records: list[RelationRecord] = []
        for result in chapter_results:
            ci = getattr(result, "chapter_index", None)
            for r in getattr(result, "relations", []):
                records.append(RelationRecord(
                    source=r.source,
                    target=r.target,
                    type=r.type,
                    sub_type=getattr(r, "sub_type", ""),
                    strength=getattr(r, "strength", 0.5),
                    evidence=[],
                    chapter_indices=[ci] if ci else [],
                ))
        return records

    def _collect_events(self, chapter_results: list[Any]) -> list[AggregatedEvent]:
        """从各章结果中收集事件"""
        events: list[AggregatedEvent] = []
        for result in chapter_results:
            ci = getattr(result, "chapter_index", None)
            for ev in getattr(result, "events", []):
                events.append(AggregatedEvent(
                    title=ev.title,
                    description=getattr(ev, "description", ""),
                    chapter_index=ci,
                    involved_entities=list(getattr(ev, "involved_entities", [])),
                    sentiment=getattr(ev, "sentiment", "neutral"),
                    importance=getattr(ev, "importance", 0.5),
                ))
        return events

    def _normalize_relations(
        self, relations: list[RelationRecord], entity_map: dict[str, EntityRecord]
    ) -> list[RelationRecord]:
        """用 canonical 名称替换关系中的实体名"""
        normalized: list[RelationRecord] = []
        for r in relations:
            src = entity_map.get(r.source, EntityRecord(name=r.source))
            tgt = entity_map.get(r.target, EntityRecord(name=r.target))
            normalized.append(RelationRecord(
                source=src.canonical or src.name,
                target=tgt.canonical or tgt.name,
                type=r.type,
                sub_type=r.sub_type,
                strength=r.strength,
                evidence=r.evidence,
                chapter_indices=r.chapter_indices,
            ))
        return normalized

    def _aggregate_events(
        self, events: list[AggregatedEvent], entity_map: dict[str, EntityRecord]
    ) -> list[AggregatedEvent]:
        """事件去重（按标题相似度）并标准化实体名称"""
        # 先用 exact title 去重
        seen_titles: set[str] = set()
        deduped: list[AggregatedEvent] = []

        for ev in sorted(events, key=lambda e: -(e.importance or 0)):
            # 标准化涉及的实体名
            normalized_entities = []
            for name in ev.involved_entities:
                record = entity_map.get(name)
                normalized_entities.append(record.canonical if record else name)

            key = ev.title.strip()
            if key and key not in seen_titles:
                seen_titles.add(key)
                deduped.append(AggregatedEvent(
                    title=ev.title,
                    description=ev.description,
                    chapter_index=ev.chapter_index,
                    involved_entities=normalized_entities,
                    sentiment=ev.sentiment,
                    importance=ev.importance,
                ))

        return sorted(deduped, key=lambda e: e.chapter_index or 0)

    def _detect_conflicts(
        self, entities: list[EntityRecord], relations: list[RelationRecord]
    ) -> list[ConflictInfo]:
        """检测数据冲突"""
        conflicts: list[ConflictInfo] = []

        # 自引用关系
        for r in relations:
            if r.source == r.target:
                conflicts.append(ConflictInfo(
                    type="relation_self_ref",
                    description=f"自引用关系: {r.source} → {r.target}",
                    entities=[r.source],
                ))

        return conflicts
