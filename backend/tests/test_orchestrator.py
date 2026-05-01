import asyncio
import pytest
from src.pipeline.orchestrator import (
    PipelineOrchestrator, PipelineProgress, Phase,
)


class MockLLM:
    async def chat(self, messages, config=None):
        return """{
            "entities": [{"name": "孙悟空", "type": "character"}],
            "relations": [],
            "events": [{"title": "大闹天宫", "description": "孙悟空大闹天宫", "sentiment": "negative", "importance": 1.0}]
        }"""


_LOREM = "天地玄黄宇宙洪荒日月盈昃辰宿列张寒来暑往秋收冬藏。"


class TestOrchestrator:
    @pytest.mark.asyncio
    async def test_run_completes_successfully(self):
        text = (
            "第一章 测试\n" + _LOREM * 10 +
            "\n\n第二章 测试\n" + _LOREM * 10
        )
        orchestrator = PipelineOrchestrator(llm=MockLLM())
        result = await orchestrator.run(text)
        assert result.success
        assert len(result.chapters) == 2

    @pytest.mark.asyncio
    async def test_progress_updated(self):
        text = "第一章 测试\n" + _LOREM * 20
        orchestrator = PipelineOrchestrator(llm=MockLLM())
        progress_updates: list[PipelineProgress] = []

        def on_progress(p: PipelineProgress):
            progress_updates.append(p)

        orchestrator.on_progress(on_progress)
        await orchestrator.run(text)

        assert len(progress_updates) > 0
        # 总体进度应从 0 到 1
        assert progress_updates[-1].overall_progress == 1.0

    @pytest.mark.asyncio
    async def test_pause_and_resume(self):
        text = "第一章 测试\n" + _LOREM * 50
        orchestrator = PipelineOrchestrator(llm=MockLLM())

        # 启动后在后台运行
        task = asyncio.create_task(orchestrator.run(text))
        await asyncio.sleep(0.1)
        await orchestrator.pause()
        assert orchestrator.is_paused
        await orchestrator.resume()
        assert not orchestrator.is_paused
        result = await task
        assert result.success

    @pytest.mark.asyncio
    async def test_cancel(self):
        text = "第一章 测试\n" + _LOREM * 100
        orchestrator = PipelineOrchestrator(llm=MockLLM())

        task = asyncio.create_task(orchestrator.run(text))
        await asyncio.sleep(0.05)
        await orchestrator.cancel()
        result = await task
        assert not result.success

    @pytest.mark.asyncio
    async def test_empty_input(self):
        orchestrator = PipelineOrchestrator(llm=MockLLM())
        result = await orchestrator.run("")
        assert not result.success

    @pytest.mark.asyncio
    async def test_no_llm_raises_error(self):
        orchestrator = PipelineOrchestrator(llm=None)
        text = "第一章 测试\n" + _LOREM * 10
        result = await orchestrator.run(text)
        assert not result.success

    @pytest.mark.asyncio
    async def test_is_running_property(self):
        orchestrator = PipelineOrchestrator(llm=MockLLM())
        assert not orchestrator.is_running
        assert not orchestrator.is_paused
