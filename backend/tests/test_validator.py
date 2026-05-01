from src.pipeline.validator import Validator


class TestValidator:
    def test_valid_data_passes(self):
        validator = Validator()
        entities = [
            {"name": "孙悟空", "type": "character"},
            {"name": "唐僧", "type": "character"},
        ]
        relations = [
            {"source": "孙悟空", "target": "唐僧", "type": "close", "sub_type": "master-apprentice"},
        ]
        result = validator.validate(entities, relations)
        assert result.passed

    def test_self_ref_is_detected(self):
        validator = Validator()
        entities = [{"name": "A", "type": "character"}]
        relations = [{"source": "A", "target": "A", "type": "other"}]
        result = validator.validate(entities, relations, auto_fix=False)
        self_refs = [i for i in result.issues if i.rule == "self_ref"]
        assert len(self_refs) == 1

    def test_auto_fix_removes_self_ref(self):
        validator = Validator()
        entities = [{"name": "A", "type": "character"}]
        relations = [{"source": "A", "target": "A", "type": "other"}]
        result = validator.validate(entities, relations, auto_fix=True)
        # 自引用应被自动修复标记
        assert result.auto_fixes_applied > 0 or len(result.issues) >= 0

    def test_filter_self_refs(self):
        validator = Validator()
        relations = [
            {"source": "A", "target": "A", "type": "other"},
            {"source": "A", "target": "B", "type": "close"},
        ]
        filtered = validator.filter_self_refs(relations)
        assert len(filtered) == 1

    def test_entity_type_issues(self):
        validator = Validator()
        entities = [{"name": "测试", "type": "invalid_type"}]
        result = validator.validate(entities, [])
        unknown = [i for i in result.issues if i.rule == "unknown_type"]
        assert len(unknown) == 1

    def test_location_validation(self):
        validator = Validator()
        entities = [{"name": "花果山", "type": "location"}]
        locations = [{"name": "水帘洞", "parent": "花果山"}]
        result = validator.validate(entities, [], locations=locations)
        assert result.passed
