"""
LLM 提取 Prompt 模板。
"""

# ── 系统级指令 ──
SYSTEM_PROMPT = """你是一位专业的小说分析专家。你的任务是从小说章节中提取结构化信息。

## 提取内容

### 1. 实体 (entities)
提取所有有意义的实体，包括：
- character: 人物（主要角色、次要角色、提及的人物）
- location: 地点（场景发生地、提及的地理位置）
- item: 物品（重要道具、武器、法宝）
- organization: 组织（门派、国家、团体）
- concept: 概念（功法、法术、特殊能力）

### 2. 关系 (relations)
实体之间的关系，归类为三种：
- close: 亲近关系（师徒、父子、朋友、夫妻、结盟）
- hostile: 敌对关系（仇敌、对抗、竞争）
- other: 其他关系（认识、同门、同乡）

### 3. 事件 (events)
本章节中的重要事件，包括：
- 主要情节推进
- 重要对话或冲突
- 关键转折点

## 输出格式

必须返回严格的 JSON 格式，直接返回 JSON 对象，不要加 markdown 代码块标记。

```json
{
  "entities": [
    {"name": "实体标准名", "type": "character/location/item/organization/concept", "aliases": ["别名1", "别名2"]}
  ],
  "relations": [
    {"source": "源实体名", "target": "目标实体名", "type": "close/hostile/other", "sub_type": "具体关系描述", "strength": 0.5}
  ],
  "events": [
    {"title": "事件标题", "description": "事件描述", "involved_entities": ["实体名1", "实体名2"], "sentiment": "positive/negative/neutral", "importance": 0.5}
  ]
}
```

## 注意事项

1. 实体名称使用小说中的标准名称
2. 关系强度 0~1，越高越强
3. 事件重要性 0~1
4. aliases 至少包含一个不同的称呼（如果有）
5. 如果某类数据不存在，返回空数组 []"""


def build_extraction_prompt(chapter_text: str, chapter_index: int, entity_dict: list[str] | None = None) -> str:
    """构建单章提取 Prompt"""
    dict_hint = ""
    if entity_dict:
        sample = entity_dict[:50]
        dict_hint = f"\n\n## 已知实体参考\n以下为小说中的高频词，可作为实体提取参考：\n{sample}"

    return f"""## 任务
请分析以下第 {chapter_index} 章的内容，提取其中的实体、关系和事件。

## 章节内容
{chapter_text}{dict_hint}

## 要求
请严格按照输出的 JSON 格式返回提取结果。"""


def build_batch_prompt(chapters: list[tuple[int, str]], entity_dict: list[str] | None = None) -> str:
    """构建批量提取 Prompt（多章合并）"""
    parts = []
    dict_hint = ""
    if entity_dict:
        sample = entity_dict[:50]
        dict_hint = f"\n\n## 已知实体参考\n以下为小说中的高频词，可作为实体提取参考：\n{sample}"

    for idx, text in chapters:
        parts.append(f"--- 第 {idx} 章 ---\n{text}")

    combined = "\n\n".join(parts)

    return f"""## 任务
请分析以下多章小说内容，逐章提取实体、关系和事件。

## 章节内容
{combined}{dict_hint}

## 要求
- 按章节分别提取，注意区分每章的新增实体和关系
- 跨章出现的同一实体使用统一名称
- 返回的 JSON 中，为每个实体/关系/事件标注其所属的 chapter_index
- 严格按照输出的 JSON 格式返回"""


BUILD_EXTRACTION_PROMPT = build_extraction_prompt
