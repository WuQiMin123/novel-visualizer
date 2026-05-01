# NovelVis — AI 小说可视化分析工具

> 上传小说，AI 自动生成人物关系图谱 · 世界地图 · 时间线 · 百科全书

---

## 项目简介

NovelVis 是一款开源 AI 小说可视化分析工具。上传 TXT/Markdown 小说，AI 自动提取人物、地点、事件，生成交互式知识图谱、世界地图、时间线等多维可视化。

适用于：网文分析、小说世界观整理、文学研究、创作辅助、同人创作参考。

## 核心功能

- **人物关系知识图谱** — 力导向关系网络图，70+ 关系类型自动识别，六大分类着色
- **小说世界地图** — 多层级交互式地图，程序化地形生成，人物轨迹动画
- **多泳道时间线** — 多源事件聚合，智能降噪，情绪标签
- **小说百科全书** — 人物/地点/物品/组织/概念分类浏览，场景索引
- **智能阅读** — 实体高亮，别名解析，书签系统
- **RAG 智能问答** — 基于原文的检索增强问答
- **设定集导出** — Markdown/Word/Excel/PDF 四种格式
- **多 LLM 支持** — 本地 Ollama + 云端 API

## 快速开始

```bash
# 环境要求：Python 3.9+ / Node.js 22+ / uv / Ollama（或云端 API）

# 1. 启动 Ollama
ollama pull qwen3:8b && ollama serve

# 2. 启动后端
cd backend && uv sync && uv run uvicorn src.api.main:app --reload

# 3. 启动前端
cd frontend && npm install && npm run dev
```

打开 http://localhost:5173 即可使用。

## 技术栈

| 层 | 技术 |
|----|------|
| 前端 | React 19 + TypeScript 5.9 + Vite 7 + Tailwind CSS 4 + shadcn/ui |
| 桌面 | Tauri 2（Rust）+ Python sidecar |
| 可视化 | D3.js + react-force-graph-2d |
| 状态管理 | Zustand 5 |
| 后端 | Python + FastAPI + aiosqlite |
| 数据库 | SQLite + ChromaDB |
| LLM | Ollama（本地）或 OpenAI 兼容 API（云端） |
| 中文 NLP | jieba 分词 |

## 文档

| 文档 | 说明 |
|------|------|
| [项目启动](docs/00-项目启动.md) | 项目总览、技术栈、里程碑 |
| [需求文档](docs/01-需求文档.md) | 用户故事、功能清单、验收标准 |
| [技术方案](docs/02-技术方案.md) | 架构设计、数据模型、API 设计 |
| [任务清单](docs/03-任务清单.md) | 可执行任务分解，25 个任务 / 约 39h |
| [开发进度](docs/04-开发进度.md) | 当前进度与里程碑跟踪 |
| [AI 上下文](docs/.claude/CLAUDE.md) | AI 项目说明书（供 Claude 读取） |

## 项目状态

当前处于 **项目启动阶段**，已完成需求分析和技术方案设计，即将进入开发阶段。

## License

AGPL-3.0
