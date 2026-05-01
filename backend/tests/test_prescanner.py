import pytest
from src.pipeline.prescanner import prescan, Prescanner, EntityCandidate


_LOREM = "天地玄黄宇宙洪荒日月盈昃辰宿列张寒来暑往秋收冬藏。"


class TestPrescanner:
    def test_returns_candidates(self):
        text = "孙悟空孙悟空孙悟空唐僧唐僧唐僧猪八戒猪八戒沙和尚沙和尚。" * 20
        result = prescan(text, min_frequency=1)
        assert len(result.candidates) > 0
        assert result.unique_candidates > 0

    def test_min_frequency_filter(self):
        text = "A" * 100 + "B" * 5 + "C" * 2
        # 用无意义字母测试过滤，对英文单词也应工作
        result_high = prescan(text, min_frequency=10)
        result_low = prescan(text, min_frequency=1)
        assert result_high.unique_candidates <= result_low.unique_candidates

    def test_stop_words_filtered(self):
        text = "的的的的了了了了是是是是在在在在" * 50
        result = prescan(text, min_frequency=1)
        stop_words_found = [c for c in result.candidates if c.name in {"的", "了", "是", "在"}]
        assert len(stop_words_found) == 0

    def test_min_word_length(self):
        text = "大大小小上上下下" * 100
        result = prescan(text, min_frequency=1, min_word_length=2)
        short = [c for c in result.candidates if len(c.name) < 2]
        assert len(short) == 0

    def test_real_chinese_text(self):
        text = (
            "话说唐僧师徒四人一路西行。孙悟空挥舞金箍棒，"
            "猪八戒扛着九齿钉耙，沙和尚挑着行李。"
            "他们来到了火焰山，只见烈焰冲天。"
        ) * 10
        result = prescan(text, min_frequency=1)
        names = [c.name for c in result.candidates]
        # 主要人物应被识别
        found = [n for n in names if n in ("孙悟空", "猪八戒", "沙和尚", "唐僧")]
        assert len(found) >= 2, f"预期至少发现2个主要人物，实际: {names}"

    def test_candidate_has_frequency(self):
        text = "孙悟空" * 100 + "唐僧" * 50
        result = prescan(text, min_frequency=1)
        if result.candidates:
            for c in result.candidates:
                assert c.frequency > 0

    def test_candidate_has_pos(self):
        text = "孙悟空大闹天宫。" * 20
        result = prescan(text, min_frequency=1)
        if result.candidates:
            for c in result.candidates:
                assert isinstance(c.pos, str)
                assert len(c.pos) > 0

    def test_result_metadata(self):
        text = "测试文本。" * 100
        result = prescan(text, min_frequency=1)
        assert result.total_words > 0
        assert isinstance(result.unique_candidates, int)
