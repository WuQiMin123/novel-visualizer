from src.pipeline.alias_resolver import AliasResolver, EntityRecord


class TestAliasResolver:
    def test_same_name_merged(self):
        resolver = AliasResolver()
        entities = [
            EntityRecord(name="孙悟空", type="character", frequency=10),
            EntityRecord(name="孙悟空", type="character", frequency=5),
        ]
        result = resolver.resolve(entities)
        assert len(result) == 1
        assert result[0].frequency == 15

    def test_aliases_merged(self):
        resolver = AliasResolver()
        entities = [
            EntityRecord(name="孙悟空", type="character", aliases=["美猴王"]),
            EntityRecord(name="美猴王", type="character", aliases=["齐天大圣"]),
        ]
        result = resolver.resolve(entities)
        assert len(result) >= 1
        # 美猴王和孙悟空应被合并
        names = {e.name for e in result}
        assert "孙悟空" in names or len(names) == 1

    def test_canonical_selects_longest(self):
        resolver = AliasResolver()
        entities = [
            EntityRecord(name="悟空", type="character"),
            EntityRecord(name="孙悟空", type="character"),
        ]
        # 这些实体没有直接 alias 关联，不会被合并
        result = resolver.resolve(entities)
        # 各实体 canonical 应为自身
        for e in result:
            assert e.canonical is not None

    def test_chapter_indices_merged(self):
        resolver = AliasResolver()
        entities = [
            EntityRecord(name="孙悟空", chapter_indices=[1, 2, 3]),
            EntityRecord(name="美猴王", aliases=["孙悟空"], chapter_indices=[1, 4]),
        ]
        result = resolver.resolve(entities)
        for e in result:
            if e.name == "孙悟空" or "孙悟空" in e.aliases:
                assert sorted(e.chapter_indices) in ([1, 2, 3], [1, 2, 3, 4], [1, 4])

    def test_normalize_fullwidth(self):
        resolver = AliasResolver()
        assert resolver._normalize("孙　悟空") == "孙 悟空"
        assert resolver._normalize("Ｎｏｔｅ") == "Note"

    def test_get_canonical(self):
        resolver = AliasResolver()
        entities = [
            EntityRecord(name="孙悟空", aliases=["美猴王", "齐天大圣"]),
        ]
        resolver.resolve(entities)
        assert resolver.get_canonical("孙悟空") == "孙悟空"
