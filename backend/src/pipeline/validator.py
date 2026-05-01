"""
数据校验模块。

整合规则引擎，对聚合后的数据进行系统性校验。
支持自动修复标记和人工审核标记。
"""

from dataclasses import dataclass, field
from typing import Any

from .rules import RuleEngine, ValidationIssue


@dataclass
class ValidationResult:
    passed: bool
    issues: list[ValidationIssue]
    summary: dict
    auto_fixes_applied: int = 0


class Validator:
    """数据校验器"""

    def __init__(self):
        self.engine = RuleEngine()

    def validate(
        self,
        entities: list[dict],
        relations: list[dict],
        locations: list[dict] | None = None,
        auto_fix: bool = True,
    ) -> ValidationResult:
        """执行全量校验"""
        self.engine.clear()
        issues: list[ValidationIssue] = []

        # 实体校验
        issues.extend(self.engine.validate_entity_types(entities))

        # 关系校验
        issues.extend(self.engine.validate_relations(relations, entities))

        # 地点校验
        if locations:
            issues.extend(self.engine.validate_locations(locations))

        # 自动修复
        fixes_applied = 0
        if auto_fix:
            issues, fixes_applied = self._apply_auto_fixes(issues, entities, relations)

        return ValidationResult(
            passed=len([i for i in issues if i.severity == "error"]) == 0,
            issues=issues,
            summary=self.engine.get_summary(),
            auto_fixes_applied=fixes_applied,
        )

    def _apply_auto_fixes(
        self, issues: list[ValidationIssue], entities: list[dict], relations: list[dict]
    ) -> tuple[list[ValidationIssue], int]:
        """应用自动修复"""
        fixed: set[str] = set()
        remaining: list[ValidationIssue] = []
        fixes = 0

        for issue in issues:
            if issue.auto_fix and issue.rule not in fixed:
                fixed.add(issue.rule)
                fixes += 1
                # 自引用关系 → 从列表中移除
                if issue.rule == "self_ref":
                    name = issue.items[0]
                    relations[:] = [r for r in relations
                                    if not (r.get("source") == name and r.get("target") == name)]
            else:
                remaining.append(issue)

        return remaining, fixes

    def filter_self_refs(self, relations: list[dict]) -> list[dict]:
        """过滤自引用关系"""
        return [r for r in relations if r.get("source") != r.get("target")]
