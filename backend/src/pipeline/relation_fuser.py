"""
关系融合器。

跨章相同关系加权合并，计算最终关系强度。
"""

from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class RelationRecord:
    source: str
    target: str
    type: str = "other"  # close/hostile/other
    sub_type: str = ""
    strength: float = 0.5
    evidence: list[str] = field(default_factory=list)
    chapter_indices: list[int] = field(default_factory=list)


class RelationFuser:
    """关系融合器"""

    def fuse(self, relations: list[RelationRecord]) -> list[RelationRecord]:
        """融合跨章相同关系"""
        groups: dict[tuple[str, str, str], RelationRecord] = {}

        for rel in relations:
            # 统一源和目标排序（无向关系方向归一化）
            a, b = sorted([rel.source, rel.target])
            key = (a, b, rel.type)

            if key in groups:
                existing = groups[key]
                # 强度加权平均（按出现次数）
                total = len(existing.chapter_indices) + len(rel.chapter_indices)
                if total > 0:
                    w1 = len(existing.chapter_indices) / total
                    w2 = len(rel.chapter_indices) / total
                    existing.strength = existing.strength * w1 + rel.strength * w2
                # 章节列表合并
                existing.chapter_indices = sorted(set(
                    existing.chapter_indices + rel.chapter_indices
                ))
                # 证据合并
                existing.evidence = list(set(existing.evidence + rel.evidence))
                # sub_type 取高频
                if rel.sub_type and rel.sub_type != existing.sub_type:
                    existing.sub_type = existing.sub_type or rel.sub_type
            else:
                groups[key] = RelationRecord(
                    source=a,
                    target=b,
                    type=rel.type,
                    sub_type=rel.sub_type,
                    strength=rel.strength,
                    evidence=list(set(rel.evidence)),
                    chapter_indices=sorted(set(rel.chapter_indices)),
                )

        return list(groups.values())

    def deduplicate_undirected(self, relations: list[RelationRecord]) -> list[RelationRecord]:
        """去重无向关系（A-B close 和 B-A close 合并）"""
        seen: set[tuple[str, str, str]] = set()
        result: list[RelationRecord] = []
        for rel in sorted(relations, key=lambda r: -r.strength):
            a, b = sorted([rel.source, rel.target])
            key = (a, b, rel.type)
            if key not in seen:
                seen.add(key)
                result.append(rel)
        return result
