from src.pipeline.rules import RuleEngine


class TestRuleEngine:
    def test_unknown_entity_type(self):
        engine = RuleEngine()
        entities = [{"name": "测试", "type": "unknown_type"}]
        issues = engine.validate_entity_types(entities)
        unknown = [i for i in issues if i.rule == "unknown_type"]
        assert len(unknown) == 1

    def test_valid_entity_type(self):
        engine = RuleEngine()
        entities = [{"name": "孙悟空", "type": "character"}]
        issues = engine.validate_entity_types(entities)
        assert len(issues) == 0

    def test_self_ref_relation(self):
        engine = RuleEngine()
        relations = [{"source": "A", "target": "A", "type": "other"}]
        entities = [{"name": "A", "type": "character"}]
        issues = engine.validate_relations(relations, entities)
        self_refs = [i for i in issues if i.rule == "self_ref"]
        assert len(self_refs) == 1

    def test_unknown_relation_type(self):
        engine = RuleEngine()
        relations = [{"source": "A", "target": "B", "type": "unknown"}]
        entities = [{"name": "A", "type": "character"}, {"name": "B", "type": "character"}]
        issues = engine.validate_relations(relations, entities)
        unknown = [i for i in issues if i.rule == "unknown_type"]
        assert len(unknown) == 1

    def test_location_parent_missing(self):
        engine = RuleEngine()
        locations = [
            {"name": "子地点", "parent": "父地点"},
        ]
        issues = engine.validate_locations(locations)
        missing = [i for i in issues if i.rule == "missing_parent"]
        assert len(missing) == 1

    def test_location_parent_exists(self):
        engine = RuleEngine()
        locations = [
            {"name": "花果山", "parent": ""},
            {"name": "水帘洞", "parent": "花果山"},
        ]
        issues = engine.validate_locations(locations)
        assert len(issues) == 0

    def test_get_summary(self):
        engine = RuleEngine()
        entities = [{"name": "测试", "type": "unknown_type"}]
        engine.validate_entity_types(entities)
        summary = engine.get_summary()
        assert summary["total"] == 1
        assert summary["by_severity"].get("warning", 0) == 1
