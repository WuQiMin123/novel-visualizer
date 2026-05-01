from src.pipeline.relation_fuser import RelationFuser, RelationRecord


class TestRelationFuser:
    def test_fuse_same_relation(self):
        fuser = RelationFuser()
        relations = [
            RelationRecord(source="孙悟空", target="唐僧", type="close", strength=0.8, chapter_indices=[1]),
            RelationRecord(source="唐僧", target="孙悟空", type="close", strength=0.9, chapter_indices=[2]),
        ]
        result = fuser.fuse(relations)
        assert len(result) == 1
        # strength 应为加权平均
        assert 0.8 < result[0].strength < 0.9
        assert result[0].chapter_indices == [1, 2]

    def test_fuse_weighed_average(self):
        fuser = RelationFuser()
        relations = [
            RelationRecord(source="A", target="B", type="close", strength=1.0, chapter_indices=[1, 2, 3]),
            RelationRecord(source="B", target="A", type="close", strength=0.0, chapter_indices=[4]),
        ]
        result = fuser.fuse(relations)
        assert len(result) == 1
        # 加权：1.0*(3/4) + 0.0*(1/4) = 0.75
        assert result[0].strength == 0.75

    def test_deduplicate_undirected(self):
        fuser = RelationFuser()
        relations = [
            RelationRecord(source="A", target="B", type="close", strength=0.9),
            RelationRecord(source="B", target="A", type="close", strength=0.8),
        ]
        result = fuser.deduplicate_undirected(relations)
        assert len(result) == 1
        # strength 取最高
        assert result[0].strength == 0.9

    def test_different_types_not_merged(self):
        fuser = RelationFuser()
        relations = [
            RelationRecord(source="A", target="B", type="close"),
            RelationRecord(source="A", target="B", type="hostile"),
        ]
        result = fuser.fuse(relations)
        assert len(result) == 2

    def test_evidence_merged(self):
        fuser = RelationFuser()
        relations = [
            RelationRecord(source="A", target="B", type="close", evidence=["证据1"]),
            RelationRecord(source="B", target="A", type="close", evidence=["证据2"]),
        ]
        result = fuser.fuse(relations)
        assert len(result) == 1
        assert len(result[0].evidence) == 2
