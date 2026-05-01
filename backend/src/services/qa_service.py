import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.chapter import Chapter
from ..llm import create_llm, LLMConfig, LLMMessage


QA_SYSTEM_PROMPT = """你是一个专业的小说分析助手。你将基于提供的小说内容片段来回答用户的问题。

规则：
1. 仅基于提供的上下文内容回答，不要编造不在上下文中的信息。
2. 如果上下文不足以回答问题，请明确说"根据提供的文本无法回答这个问题"。
3. 回答要简洁、准确，使用中文。
4. 在回答中引用相关章节编号，格式如"（第X章）"。
"""


async def ask_question(
    db: AsyncSession,
    novel_id: str,
    question: str,
    model: str | None = None,
) -> dict:
    # 1. Search chapters for relevant context
    result = await db.execute(
        select(Chapter)
        .where(Chapter.novel_id == novel_id)
        .order_by(Chapter.index)
    )
    chapters = result.scalars().all()

    if not chapters:
        return {"answer": "该小说暂无章节内容，无法回答问题。", "chapters_used": []}

    # 2. Simple keyword-based retrieval: find chapters containing question keywords
    keywords = [w for w in _tokenize(question) if len(w) > 1]
    scored: list[tuple[int, str, str]] = []  # (score, chapter_title, content_snippet)

    for ch in chapters:
        score = 0
        content_lower = ch.content.lower() if ch.content else ""
        for kw in keywords:
            score += content_lower.count(kw.lower())
        if score > 0:
            snippet = ch.content[:500] if ch.content else ""
            scored.append((score, ch.title or f"第{ch.index}章", snippet))

    # Sort by relevance score descending, take top 5
    scored.sort(key=lambda x: x[0], reverse=True)
    top_chapters = scored[:5]

    # 3. Build context and prompt
    if top_chapters:
        context_parts = []
        chapters_used = []
        for score, title, snippet in top_chapters:
            context_parts.append(f"### {title}\n{snippet}")
            chapters_used.append(title)
        context = "\n\n".join(context_parts)
    else:
        # Fallback: use first few chapters
        fallback = chapters[:3]
        context_parts = []
        chapters_used = []
        for ch in fallback:
            title = ch.title or f"第{ch.index}章"
            context_parts.append(f"### {title}\n{(ch.content or '')[:500]}")
            chapters_used.append(title)
        context = "\n\n".join(context_parts)

    # 4. Call LLM
    llm_config = LLMConfig(temperature=0.3, max_tokens=2048)
    if model:
        llm_config.model = model

    llm = create_llm(llm_config)

    messages = [
        LLMMessage(role="system", content=QA_SYSTEM_PROMPT),
        LLMMessage(role="user", content=f"小说内容：\n{context}\n\n问题：{question}"),
    ]

    try:
        answer = await llm.chat(messages)
    except Exception as e:
        answer = f"抱歉，回答问题时出现错误：{str(e)}"

    return {
        "answer": answer,
        "chapters_used": chapters_used,
    }


def _tokenize(text: str) -> list[str]:
    """Tokenize Chinese text using jieba"""
    import jieba
    import re

    words = jieba.lcut(text)
    result = []
    for w in words:
        w = w.strip()
        if not w:
            continue
        # Keep meaningful words (2+ Chinese chars or 3+ English letters)
        if re.match(r"^[一-鿿]+$", w):
            if len(w) >= 2:
                result.append(w)
        elif len(w) >= 3:
            result.append(w.lower())
    return result
