import pytest
from src.pipeline.chunker import chunk_text, ChapterInfo, _cn2int, _extract_number, _is_chapter_heading


class TestChineseNumber:
    def test_basic(self):
        assert _cn2int("一") == 1
        assert _cn2int("十") == 10
        assert _cn2int("十一") == 11
        assert _cn2int("二十") == 20
        assert _cn2int("一百二十三") == 123
        assert _cn2int("九千九百九十九") == 9999

    def test_digit_string(self):
        assert _cn2int("42") == 42
        assert _cn2int("100") == 100


class TestChapterHeading:
    def test_cn_zhang(self):
        assert _is_chapter_heading("第一章 相遇")
        assert _is_chapter_heading("第一百回 悟空成正果")

    def test_cn_pre(self):
        assert _is_chapter_heading("序章")
        assert _is_chapter_heading("楔子")
        assert _is_chapter_heading("序幕")

    def test_cn_post(self):
        assert _is_chapter_heading("尾声")
        assert _is_chapter_heading("后记")

    def test_english(self):
        assert _is_chapter_heading("Chapter 1 The Beginning")
        assert _is_chapter_heading("CHAPTER 10")

    def test_not_heading(self):
        assert not _is_chapter_heading("这是正文内容。")
        assert not _is_chapter_heading("")
        assert not _is_chapter_heading("很长的一句话包含句号。第一章从这里开始。")


class TestExtractNumber:
    def test_cn_zhang(self):
        assert _extract_number("第一章 相遇") == 1
        assert _extract_number("第一百回") == 100

    def test_english(self):
        assert _extract_number("Chapter 5") == 5
        assert _extract_number("CHAPTER 42") == 42

    def test_no_number(self):
        assert _extract_number("序章") is None
        assert _extract_number("你好") is None


_LOREM = "天地玄黄宇宙洪荒日月盈昃辰宿列张寒来暑往秋收冬藏。"


class TestChunker:
    def test_simple_split(self):
        text = (
            "第一章 相遇\n" + _LOREM * 5 +
            "\n\n第二章 离别\n" + _LOREM * 5
        )
        chapters = chunk_text(text)
        assert len(chapters) == 2
        assert chapters[0].index == 1
        assert "相遇" in chapters[0].title
        assert chapters[1].index == 2
        assert "离别" in chapters[1].title

    def test_xitihu(self):
        text = (
            "第一回 石猴出世\n" + _LOREM * 5 +
            "\n\n第二回 悟道修真\n" + _LOREM * 5
        )
        chapters = chunk_text(text)
        assert len(chapters) == 2
        assert chapters[0].index == 1
        assert chapters[1].index == 2

    def test_english(self):
        text = (
            "Chapter 1 The Beginning\n" + _LOREM * 5 +
            "\n\nChapter 2 The End\n" + _LOREM * 5
        )
        chapters = chunk_text(text)
        assert len(chapters) == 2
        assert chapters[0].index == 1
        assert chapters[1].index == 2

    def test_prologue(self):
        text = (
            "序章\n" + _LOREM * 3 +
            "\n\n第一章 正文\n" + _LOREM * 5
        )
        chapters = chunk_text(text)
        assert len(chapters) == 2
        assert "序" in chapters[0].title
        assert chapters[0].index == 0

    def test_epilogue(self):
        text = (
            "第一章 开始\n" + _LOREM * 5 +
            "\n\n尾声\n" + _LOREM * 3
        )
        chapters = chunk_text(text)
        assert len(chapters) == 2
        assert "尾声" in chapters[1].title

    def test_fallback_paragraph_split(self):
        text = "\n\n".join([f"这是第{i}段的内容。" for i in range(1, 51)])
        chapters = chunk_text(text)
        assert 2 <= len(chapters) <= 30
        assert all(c.index >= 1 for c in chapters)
        assert all(c.word_count > 0 for c in chapters)

    def test_word_count(self):
        content = _LOREM * 10
        text = "第一章 测试\n" + content
        chapters = chunk_text(text)
        assert len(chapters) == 1
        assert chapters[0].word_count >= 200

    def test_empty(self):
        assert chunk_text("") == []

    def test_single_chapter(self):
        chapters = chunk_text("这是一篇没有章节的短文。只有一段。")
        assert len(chapters) == 1

    def test_short_chapter_merged(self):
        text = (
            "第一章 正文\n" + _LOREM * 10 +
            "\n\n第二章\n短\n\n第三章\n" + _LOREM * 10
        )
        chapters = chunk_text(text)
        # 第二章过短（1字），应合并到第一章或第三章
        assert len(chapters) == 2

    def test_content_boundary(self):
        text = (
            "第一章 A\n" + _LOREM * 3 +
            "\n\n第二章 B\n" + _LOREM * 3 +
            "\n\n第三章 C\n" + _LOREM * 3
        )
        chapters = chunk_text(text)
        assert len(chapters) == 3
        assert _LOREM * 3 in chapters[0].content
        assert _LOREM * 3 in chapters[1].content
        assert _LOREM * 3 in chapters[2].content
        assert "第二章" not in chapters[0].content

    def test_preserve_original_title(self):
        text = (
            "第一章 相遇\n" + _LOREM * 5 +
            "\n\n第二章 离别\n" + _LOREM * 5
        )
        chapters = chunk_text(text)
        assert chapters[0].title == "第一章 相遇"
        assert chapters[1].title == "第二章 离别"

    def test_three_chapters_accurate(self):
        text = (
            "第一章 开头\n" + _LOREM * 5 +
            "\n\n第二章 发展\n" + _LOREM * 5 +
            "\n\n第三章 结局\n" + _LOREM * 5
        )
        chapters = chunk_text(text)
        assert len(chapters) == 3
        assert [c.index for c in chapters] == [1, 2, 3]
        assert [c.title for c in chapters] == ["第一章 开头", "第二章 发展", "第三章 结局"]
