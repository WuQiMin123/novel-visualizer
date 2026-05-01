"""
智能章节切分模块。

支持常见章节格式：
  - 中文：第X章、第X回、第X节、第X卷
  - 特殊：序章、楔子、引子、尾声、后记、番外
  - 英文：Chapter X, Ch.X, CHAPTER X
  - 兜底：按段落分组
"""

import re
from dataclasses import dataclass


@dataclass
class ChapterInfo:
    index: int
    title: str
    content: str
    word_count: int = 0


_CN_NUM = {
    "零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
    "六": 6, "七": 7, "八": 8, "九": 9,
    "十": 10, "百": 100, "千": 1000,
    "壹": 1, "贰": 2, "叁": 3, "肆": 4, "伍": 5,
    "陆": 6, "柒": 7, "捌": 8, "玖": 9, "拾": 10,
}


def _cn2int(text: str) -> int:
    if text.isdigit():
        return int(text)
    total, current = 0, 0
    for ch in text:
        val = _CN_NUM.get(ch)
        if val is None:
            continue
        if val >= 10:
            if current == 0:
                current = 1
            total += current * val
            current = 0
        else:
            current += val
    return total + current


_HEADING_PATTERNS: list[tuple[str, re.Pattern, bool]] = [
    ("cn_pre", re.compile(r"^(序章|楔子|引子|前言|序言|序幕)$"), False),
    ("cn_post", re.compile(r"^(尾声|后记|终章|结局|番外|附录)"), False),
    ("cn_inter", re.compile(r"^(间章|插曲|过渡|番外篇)"), False),
    ("cn_numered", re.compile(r"第\s*([\d零一二三四五六七八九十百千]+)\s*([章回节卷部])"), True),
    ("en_chapter", re.compile(r"(?:Chapter|CHAPTER|Ch\.?|ch\.?)\s*([\dIVXLCDM]+)"), True),
    ("cn_other", re.compile(r"第\s*([\d零一二三四五六七八九十百千]+)\s*(话|期|弹|幕|场|景)"), True),
]


def _extract_number(text: str) -> int | None:
    for _, pat, has_num in _HEADING_PATTERNS:
        if not has_num:
            continue
        m = pat.search(text)
        if m:
            num_str = m.group(1)
            if num_str.isdigit():
                return int(num_str)
            return _cn2int(num_str)
    return None


def _is_chapter_heading(line: str) -> bool:
    stripped = line.strip()
    if not stripped or len(stripped) > 60:
        return False
    if re.search(r"[。！？；：，]", stripped):
        return False
    for _, pat, _ in _HEADING_PATTERNS:
        if pat.search(stripped):
            return True
    if len(stripped) <= 20 and re.search(r"[章回节卷部话篇]$", stripped):
        return True
    return False


class Chunker:
    def __init__(self, text: str):
        self.text = text
        self.lines = text.split("\n")

    def split(self, min_chapter_words: int = 30) -> list[ChapterInfo]:
        raw = self._split_by_headings()
        if not raw or len(raw) <= 1:
            raw = self._fallback_split()
        else:
            raw = self._merge_short_chapters(raw, min_chapter_words)
        return raw

    def _split_by_headings(self) -> list[ChapterInfo]:
        chapters: list[ChapterInfo] = []
        pending_title: str | None = None
        pending_lines: list[str] = []

        for line in self.lines:
            if _is_chapter_heading(line):
                if pending_title is not None:
                    # 保存上一章
                    chapters.append(self._make_chapter(pending_title, pending_lines))
                pending_title = line.strip()
                pending_lines = []
            else:
                if pending_title is None:
                    # 正文出现在任何标题之前 → 视为前言
                    pending_title = "序章"
                pending_lines.append(line)

        # 处理最后一章
        if pending_title is not None:
            chapters.append(self._make_chapter(pending_title, pending_lines))

        return chapters

    def _make_chapter(self, title: str, lines: list[str]) -> ChapterInfo:
        content = "\n".join(lines).strip()
        idx = _extract_number(title) or (0 if title == "序章" else None)
        if idx is None:
            idx = 1
            m = re.search(r"\d+", title)
            if m:
                idx = int(m.group())
        return ChapterInfo(
            index=idx,
            title=title,
            content=content,
            word_count=len(content.replace("\n", "").replace(" ", "").replace("　", "")),
        )

    def _merge_short_chapters(self, chapters: list[ChapterInfo], min_words: int) -> list[ChapterInfo]:
        result: list[ChapterInfo] = []
        for ch in chapters:
            if ch.word_count < min_words and result:
                prev = result[-1]
                merged_content = prev.content + f"\n\n--- {ch.title} ---\n" + ch.content
                result[-1] = ChapterInfo(
                    index=prev.index,
                    title=prev.title,
                    content=merged_content,
                    word_count=len(merged_content.replace("\n", "").replace(" ", "").replace("　", "")),
                )
            else:
                result.append(ch)
        self._renumber(result)
        return result

    def _renumber(self, chapters: list[ChapterInfo]) -> None:
        used: set[int] = set()
        for ch in chapters:
            if ch.index in used:
                ch.index = max(used) + 1 if used else 1
            used.add(ch.index)

    def _fallback_split(self) -> list[ChapterInfo]:
        paragraphs = re.split(r"\n\s*\n", self.text.strip())
        if not paragraphs or paragraphs == [""]:
            return []
        n = len(paragraphs)
        group_size = max(1, n // 20) if n > 30 else max(1, n // 3)
        chapters: list[ChapterInfo] = []
        for i in range(0, n, group_size):
            group = paragraphs[i:i + group_size]
            idx = len(chapters) + 1
            content = "\n".join(group).strip()
            chapters.append(ChapterInfo(
                index=idx,
                title=f"第{idx}章",
                content=content,
                word_count=len(content.replace("\n", "")),
            ))
        return chapters


def chunk_text(text: str, min_chapter_words: int = 30) -> list[ChapterInfo]:
    return Chunker(text).split(min_chapter_words=min_chapter_words)
