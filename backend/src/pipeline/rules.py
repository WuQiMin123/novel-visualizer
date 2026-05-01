"""
数据校验规则引擎。

定义一系列校验规则，对聚合后的实体、关系、事件数据进行质量检查。
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ValidationIssue:
    severity: str  # error / warning / info
    category: str  # entity / relation / event / location
    rule: str
    message: str
    items: list[str] = field(default_factory=list)
    auto_fix: bool = False


# ── 内置规则定义 ──

# 实体类型与常见关系冲突
_TYPE_RELATION_CONSTRAINTS: dict[str, set[str]] = {
    "father": {"character"},
    "mother": {"character"},
    "son": {"character"},
    "daughter": {"character"},
    "master": {"character"},
    "apprentice": {"character"},
    "friend": {"character"},
    "enemy": {"character"},
    "ally": {"character"},
    "married": {"character"},
    "located_in": {"location"},
    "belongs_to": {"organization", "location"},
    "owns": {"item"},
    "uses": {"item"},
}

# 不可同时为 True 的关系对（互斥关系）
_MUTUALLY_EXCLUSIVE_TYPES: list[tuple[str, str]] = [
    ("close", "hostile"),
]


class RuleEngine:
    """校验规则引擎"""

    def __init__(self):
        self.issues: list[ValidationIssue] = []

    def validate_entity_types(self, entities: list[dict]) -> list[ValidationIssue]:
        """检查实体类型一致性"""
        issues: list[ValidationIssue] = []
        for ent in entities:
            name = ent.get("name", "")
            etype = ent.get("type", "")
            if etype not in ("character", "location", "item", "organization", "concept"):
                issues.append(ValidationIssue(
                    severity="warning",
                    category="entity",
                    rule="unknown_type",
                    message=f"实体 '{name}' 使用了未知类型 '{etype}'",
                    items=[name],
                ))
        self.issues.extend(issues)
        return issues

    def validate_relations(self, relations: list[dict], entities: list[dict]) -> list[ValidationIssue]:
        """检查关系合理性"""
        issues: list[ValidationIssue] = []
        entity_map: dict[str, dict] = {e.get("name", ""): e for e in entities}

        for rel in relations:
            source_name = rel.get("source", "")
            target_name = rel.get("target", "")
            rel_type = rel.get("type", "")
            sub_type = rel.get("sub_type", "")

            # 自引用关系
            if source_name and target_name and source_name == target_name:
                issues.append(ValidationIssue(
                    severity="warning",
                    category="relation",
                    rule="self_ref",
                    message=f"自引用关系: {source_name} → {target_name}",
                    items=[source_name],
                    auto_fix=True,
                ))

            # 关系类型合法性
            if rel_type not in ("close", "hostile", "other"):
                issues.append(ValidationIssue(
                    severity="warning",
                    category="relation",
                    rule="unknown_type",
                    message=f"关系使用了未知类型 '{rel_type}'",
                    items=[source_name, target_name],
                ))

            # 子类型与实体类型匹配
            src = entity_map.get(source_name)
            tgt = entity_map.get(target_name)
            if sub_type in _TYPE_RELATION_CONSTRAINTS:
                allowed = _TYPE_RELATION_CONSTRAINTS[sub_type]
                if src and src.get("type") not in allowed:
                    issues.append(ValidationIssue(
                        severity="warning",
                        category="relation",
                        rule="type_mismatch",
                        message=f"'{source_name}' 类型为 '{src.get('type')}'，"
                                f"但关系子类型 '{sub_type}' 要求实体类型为 {allowed}",
                        items=[source_name],
                    ))
                if tgt and tgt.get("type") not in allowed:
                    issues.append(ValidationIssue(
                        severity="warning",
                        category="relation",
                        rule="type_mismatch",
                        message=f"'{target_name}' 类型为 '{tgt.get('type')}'，"
                                f"但关系子类型 '{sub_type}' 要求实体类型为 {allowed}",
                        items=[target_name],
                    ))

        self.issues.extend(issues)
        return issues

    def validate_locations(self, locations: list[dict]) -> list[ValidationIssue]:
        """检查地点层级归属合理性"""
        issues: list[ValidationIssue] = []
        name_map = {loc.get("name", ""): loc for loc in locations}

        for loc in locations:
            name = loc.get("name", "")
            parent = loc.get("parent", "")
            if parent and parent not in name_map and parent != name:
                issues.append(ValidationIssue(
                    severity="warning",
                    category="location",
                    rule="missing_parent",
                    message=f"地点 '{name}' 的父级 '{parent}' 不存在",
                    items=[name, parent],
                ))

        self.issues.extend(issues)
        return issues

    def get_summary(self) -> dict:
        """获取校验摘要"""
        by_severity: dict[str, int] = {}
        by_category: dict[str, int] = {}
        for issue in self.issues:
            by_severity[issue.severity] = by_severity.get(issue.severity, 0) + 1
            by_category[issue.category] = by_category.get(issue.category, 0) + 1
        return {
            "total": len(self.issues),
            "by_severity": by_severity,
            "by_category": by_category,
            "auto_fixable": sum(1 for i in self.issues if i.auto_fix),
        }

    def clear(self) -> None:
        self.issues.clear()
