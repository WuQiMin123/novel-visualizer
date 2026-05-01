from ..services import entity_service, relation_service, event_service, chapter_service


async def export_markdown(db, novel_id: str, novel_title: str) -> str:
    """Export all world-building data as Markdown."""
    entities = await entity_service.list_entities(db, novel_id, scope="full")
    relations = await relation_service.list_relations(db, novel_id, scope="full")
    events = await event_service.list_events(db, novel_id, scope="full")
    chapters = await chapter_service.list_chapters(db, novel_id)

    lines = [
        f"# {novel_title} — 设定集",
        "",
        f"生成时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "---",
        "",
        "## 目录",
        "",
        f"1. [人物](#人物)",
        f"2. [地点](#地点)",
        f"3. [物品](#物品)",
        f"4. [组织](#组织)",
        f"5. [概念](#概念)",
        f"6. [关系图谱](#关系图谱)",
        f"7. [事件时间线](#事件时间线)",
        f"8. [章节概览](#章节概览)",
        "",
        "---",
        "",
    ]

    # Group entities by type
    type_groups: dict[str, list] = {"character": [], "location": [], "item": [], "organization": [], "concept": []}
    for e in entities:
        t = e.get("type", "concept")
        if t not in type_groups:
            t = "concept"
        type_groups[t].append(e)

    type_labels = {
        "character": "人物",
        "location": "地点",
        "item": "物品",
        "organization": "组织",
        "concept": "概念",
    }

    for etype, label in type_labels.items():
        items = type_groups.get(etype, [])
        lines.append(f"## {label}")
        lines.append("")
        if not items:
            lines.append("（暂无数据）")
            lines.append("")
            continue

        for e in items:
            lines.append(f"### {e['name']}")
            if e.get("aliases"):
                lines.append(f"- **别名**: {'、'.join(e['aliases'])}")
            if e.get("description"):
                lines.append(f"- **描述**: {e['description']}")
            lines.append(f"- **出现频次**: {e.get('frequency', 0)}")
            if e.get("chapter_indices"):
                ch_list = sorted(e["chapter_indices"])
                lines.append(f"- **出现章节**: 第{'、'.join(str(c) for c in ch_list)}章")
            if e.get("first_chapter") is not None:
                lines.append(f"- **首次出现**: 第{e['first_chapter']}章")
            lines.append("")

    # Relations
    lines.append("## 关系图谱")
    lines.append("")
    if not relations:
        lines.append("（暂无数据）")
        lines.append("")
    else:
        # Group by type
        by_type: dict[str, list] = {}
        for r in relations:
            by_type.setdefault(r["type"], []).append(r)

        type_names = {"close": "亲近关系", "hostile": "敌对关系", "other": "其他关系"}
        for t, label in type_names.items():
            items = by_type.get(t, [])
            if not items:
                continue
            lines.append(f"### {label}")
            for r in items:
                strength_desc = f" (强度: {r['strength']:.1f})" if r.get("strength") else ""
                label_desc = f" [{r.get('sub_type')}]" if r.get("sub_type") else ""
                lines.append(f"- {r['source']} ←{label_desc}→ {r['target']}{strength_desc}")
            lines.append("")

    # Events
    lines.append("## 事件时间线")
    lines.append("")
    if not events:
        lines.append("（暂无数据）")
        lines.append("")
    else:
        events_sorted = sorted(events, key=lambda e: (e.get("chapter_index", 0) or 0, -(e.get("importance", 0) or 0)))
        for ev in events_sorted:
            ch = ev.get("chapter_index", "?")
            title = ev.get("title", "未命名事件")
            desc = ev.get("description", "")
            entities_list = ev.get("involved_entities", [])
            sentiment = ev.get("sentiment", "")
            sentiment_str = f" [{sentiment}]" if sentiment else ""
            lines.append(f"- **第{ch}章**: {title}{sentiment_str}")
            if desc:
                lines.append(f"  - {desc}")
            if entities_list:
                lines.append(f"  - 参与: {'、'.join(entities_list[:5])}")
            lines.append("")

    # Chapters overview
    lines.append("## 章节概览")
    lines.append("")
    if not chapters:
        lines.append("（暂无数据）")
    else:
        for ch in chapters:
            title = ch.get("title", "")
            wc = ch.get("word_count", 0)
            ch_title = f"第{ch['index']}章"
            if title:
                ch_title += f" — {title}"
            if wc:
                ch_title += f" ({wc}字)"
            lines.append(f"- {ch_title}")

    return "\n".join(lines)


async def export_json(db, novel_id: str) -> dict:
    """Export all world-building data as structured JSON."""
    entities = await entity_service.list_entities(db, novel_id, scope="full")
    relations = await relation_service.list_relations(db, novel_id, scope="full")
    events = await event_service.list_events(db, novel_id, scope="full")
    chapters = await chapter_service.list_chapters(db, novel_id)

    return {
        "entities": entities,
        "relations": relations,
        "events": events,
        "chapters": chapters,
    }
