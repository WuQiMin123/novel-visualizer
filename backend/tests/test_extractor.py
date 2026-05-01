"""
Extractor 模块测试。

由于 LLM 调用无法在单元测试中真实执行，使用 mock 模拟 LLM 返回。
"""

import json
import pytest
from src.pipeline.extractor import (
    Extractor, ExtractionResult,
    ExtractedEntity, ExtractedRelation, ExtractedEvent,
)


class MockLLM:
    """模拟 LLM，返回预设的 JSON 文本"""

    def __init__(self, response: str = ""):
        self.response = response
        self.last_messages = None

    async def chat(self, messages, config=None):
        self.last_messages = messages
        return self.response


class TestJSONParsing:
    def test_clean_markdown_json(self):
        llm = MockLLM()
        ext = Extractor(llm)
        text = '```json\n{"entities": []}\n```'
        result = ext._clean_json(text)
        assert result == '{"entities": []}'

    def test_clean_with_prefix_text(self):
        llm = MockLLM()
        ext = Extractor(llm)
        text = '根据分析，结果如下：\n{"entities": [{"name": "孙悟空"}]}'
        result = ext._clean_json(text)
        data = ext._parse_json(text)
        assert data["entities"][0]["name"] == "孙悟空"

    def test_repair_truncated(self):
        llm = MockLLM()
        ext = Extractor(llm)
        text = '{"entities": [], "relations": [], "events": []'
        result = ext._repair_json(text)
        assert result.endswith("}")

    def test_repair_single_quotes(self):
        llm = MockLLM()
        ext = Extractor(llm)
        text = "{'entities': [{'name': 'test'}]}"
        result = ext._repair_json(text)
        data = json.loads(result)
        assert data["entities"][0]["name"] == "test"

    def test_parse_valid_json(self):
        llm = MockLLM()
        ext = Extractor(llm)
        text = '{"entities": [{"name": "孙悟空", "type": "character"}]}'
        data = ext._parse_json(text)
        assert data["entities"][0]["name"] == "孙悟空"



class TestExtractorWithMock:
    def test_extract_chapter_returns_result(self):
        mock = MockLLM(response='{"entities": [], "relations": [], "events": []}')
        ext = Extractor(mock)
        import asyncio
        result = asyncio.run(ext.extract_chapter(1, "test content"))
        assert isinstance(result, ExtractionResult)
        assert result.chapter_index == 1

    def test_extract_entities(self):
        mock = MockLLM(response='''{
            "entities": [
                {"name": "孙悟空", "type": "character", "aliases": ["美猴王"]},
                {"name": "花果山", "type": "location"}
            ],
            "relations": [],
            "events": []
        }''')
        ext = Extractor(mock)
        import asyncio
        result = asyncio.run(ext.extract_chapter(1, "test"))
        assert len(result.entities) == 2
        assert result.entities[0].name == "孙悟空"
        assert result.entities[0].type == "character"
        assert result.entities[0].aliases == ["美猴王"]

    def test_extract_relations(self):
        mock = MockLLM(response='''{
            "entities": [{"name": "唐僧", "type": "character"}, {"name": "孙悟空", "type": "character"}],
            "relations": [{"source": "唐僧", "target": "孙悟空", "type": "close", "sub_type": "师徒", "strength": 0.9}],
            "events": []
        }''')
        ext = Extractor(mock)
        import asyncio
        result = asyncio.run(ext.extract_chapter(1, "test"))
        assert len(result.relations) == 1
        assert result.relations[0].source == "唐僧"
        assert result.relations[0].type == "close"
        assert result.relations[0].strength == 0.9

    def test_extract_events(self):
        mock = MockLLM(response='''{
            "entities": [{"name": "孙悟空", "type": "character"}],
            "relations": [],
            "events": [{"title": "大闹天宫", "description": "孙悟空大闹天宫", "sentiment": "negative", "importance": 1.0}]
        }''')
        ext = Extractor(mock)
        import asyncio
        result = asyncio.run(ext.extract_chapter(1, "test"))
        assert len(result.events) == 1
        assert result.events[0].title == "大闹天宫"
        assert result.events[0].sentiment == "negative"

    def test_empty_extraction(self):
        mock = MockLLM(response='{"entities": [], "relations": [], "events": []}')
        ext = Extractor(mock)
        import asyncio
        result = asyncio.run(ext.extract_chapter(1, ""))
        assert len(result.entities) == 0
        assert len(result.relations) == 0
        assert len(result.events) == 0

    def test_missing_fields_default_to_empty(self):
        mock = MockLLM(response='{}')
        ext = Extractor(mock)
        import asyncio
        result = asyncio.run(ext.extract_chapter(1, "test"))
        assert len(result.entities) == 0
        assert len(result.relations) == 0
        assert len(result.events) == 0

    def test_extractor_uses_entity_dict(self):
        mock = MockLLM(response='{"entities": [], "relations": [], "events": []}')
        ext = Extractor(mock, entity_dict=["孙悟空", "唐僧"])
        assert ext.entity_dict == ["孙悟空", "唐僧"]
        # entity_dict 应传入 prompt
        import asyncio
        asyncio.run(ext.extract_chapter(1, "test"))
        user_msg = mock.last_messages[1]
        assert user_msg.role == "user"


