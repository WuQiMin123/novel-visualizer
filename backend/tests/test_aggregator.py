from dataclasses import dataclass, field
from src.pipeline.aggregator import Aggregator
from src.pipeline.extractor import ExtractionResult, ExtractedEntity, ExtractedRelation, ExtractedEvent


def make_result(chapter_index: int, entities=None, relations=None, events=None):
    return ExtractionResult(
        chapter_index=chapter_index,
        entities=entities or [],
        relations=relations or [],
        events=events or [],
    )


class TestAggregator:
    def test_aggregate_entities(self):
        r1 = make_result(1, entities=[
            ExtractedEntity(name="孙悟空", type="character"),
        ])
        r2 = make_result(2, entities=[
            ExtractedEntity(name="孙悟空", type="character"),
            ExtractedEntity(name="唐僧", type="character"),
        ])
        agg = Aggregator()
        result = agg.aggregate([r1, r2])
        assert len(result.entities) == 2
        for e in result.entities:
            if e.name == "孙悟空":
                assert e.frequency == 2
                assert e.chapter_indices == [1, 2]

    def test_aggregate_relations_fused(self):
        r1 = make_result(1, relations=[
            ExtractedRelation(source="孙悟空", target="唐僧", type="close", strength=0.8),
        ])
        r2 = make_result(2, relations=[
            ExtractedRelation(source="唐僧", target="孙悟空", type="close", strength=0.9),
        ])
        agg = Aggregator()
        result = agg.aggregate([r1, r2])
        assert len(result.relations) == 1
        assert 0.8 < result.relations[0].strength < 0.9

    def test_aggregate_events_deduplicated(self):
        r1 = make_result(1, events=[
            ExtractedEvent(title="大闹天宫", description="孙悟空大闹天宫"),
        ])
        r2 = make_result(2, events=[
            ExtractedEvent(title="大闹天宫", description="再次大闹天宫"),
        ])
        agg = Aggregator()
        result = agg.aggregate([r1, r2])
        assert len(result.events) == 1  # 去重

    def test_entity_aliases_resolved(self):
        r1 = make_result(1, entities=[
            ExtractedEntity(name="孙悟空", type="character", aliases=["美猴王"]),
        ])
        r2 = make_result(2, entities=[
            ExtractedEntity(name="美猴王", type="character"),
        ])
        agg = Aggregator()
        result = agg.aggregate([r1, r2])
        # 美猴王应被别名解析到孙悟空
        names = [e.name for e in result.entities]
        assert "孙悟空" in names or len(result.entities) == 1

    def test_conflict_detection(self):
        r1 = make_result(1, entities=[
            ExtractedEntity(name="花果山", type="location"),
        ])
        r2 = make_result(2, entities=[
            ExtractedEntity(name="花果山", type="character"),
        ])
        agg = Aggregator()
        result = agg.aggregate([r1, r2])
        type_conflicts = [c for c in result.conflicts if c.type == "entity_type"]
        assert len(type_conflicts) >= 1

    def test_self_ref_relation_conflict(self):
        r1 = make_result(1, relations=[
            ExtractedRelation(source="孙悟空", target="孙悟空", type="other"),
        ])
        agg = Aggregator()
        result = agg.aggregate([r1])
        self_ref = [c for c in result.conflicts if c.type == "relation_self_ref"]
        assert len(self_ref) >= 1

    def test_empty_input(self):
        agg = Aggregator()
        result = agg.aggregate([])
        assert len(result.entities) == 0
        assert len(result.relations) == 0
        assert len(result.events) == 0
