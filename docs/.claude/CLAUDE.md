# AI 项目上下文 — NovelVis

> **项目名称**：NovelVis — AI 小说可视化分析工具
> **最后更新**：2026-04-30

---

> **本文档的作用**：当 AI（Claude Code、Cursor 等）开始工作时，先读取此文件。它能在 30 秒内理解项目全貌，而不需要逐个文件摸索。

---

## 项目概述

一款以阅读器为核心的 AI 小说可视化分析工具。上传小说自动分章→全文 AI 分析→在阅读器中分章阅读，侧边面板展示当前章节的人物关系图谱、世界地图、时间线、百科。支持"本章"和"全书"两种视角切换。

面向网文读者、小说作者、文学研究者和同人创作者。

## 技术栈

| 层级 | 技术 | 版本 |
|------|------|------|
| 前端 | React + TypeScript + Vite + Tailwind CSS 4 + shadcn/ui | 19 / 5.9 / 7 / 4 |
| 可视化 | 自研轻量图谱（SVG）+ D3.js + 自研 SVG 地图引擎 | latest |
| 状态管理 | Zustand | 5 |
| 后端 | Python FastAPI + aiosqlite | latest |
| 数据库 | SQLite + ChromaDB | latest |
| LLM | Ollama（本地）或 OpenAI 兼容 API（云端） | — |
| 桌面端 | Tauri 2（Rust）+ Python sidecar | 2 |
| 中文 NLP | jieba | latest |

## 目录结构

```
novel-visualizer/
├── frontend/                   # React 前端
│   └── src/
│       ├── components/
│       │   ├── ui/            # shadcn/ui 组件
│       │   ├── layout/        # 布局组件
│       │   └── visualization/ # 可视化 (Graph/Map/Timeline)
│       ├── pages/             # Bookshelf/GraphView/MapView/...
│       ├── stores/            # Zustand stores
│       ├── services/          # API 调用
│       ├── types/             # TS 类型
│       └── hooks/             # 自定义 Hooks
├── backend/                    # Python 后端
│   └── src/
│       ├── api/               # FastAPI 路由
│       ├── service/           # 业务逻辑
│       ├── models/            # SQLAlchemy 模型
│       ├── pipeline/          # 分析管线 (chunker/prescanner/extractor/aggregator/validator)
│       ├── llm/               # LLM 抽象层 (base/ollama/cloud)
│       └── db/                # 数据库配置
├── desktop/                    # Tauri 2 桌面端
├── docs/                       # 项目文档
└── tests/                      # 测试
```

## 开发规范

### 语言要求

- 代码注释使用中文
- Git 提交信息使用中文
- 文档使用中文

### 命名规范

- Python：变量用 snake_case，类名用 PascalCase
- TypeScript/React：组件用 PascalCase，函数用 camelCase，文件用 kebab-case
- API 路径：小写 + 下划线 `/api/v1/novel_list`

### Git 规范

- 分支命名：`feature/xxx`, `fix/xxx`, `docs/xxx`
- 提交格式：`[类型]: 描述`（如 `feat: 添加人物关系图谱组件`）

### 测试规范

- 后端单元测试用 pytest，放在 `tests/backend/` 目录
- 前端组件测试用 Vitest，放在组件同级 `__tests__/` 目录
- 每个新函数必须包含至少一个测试用例

## 文档导航

| 文档 | 路径 |
|------|------|
| 项目启动 | `docs/00-项目启动.md` |
| 需求文档 | `docs/01-需求文档.md` |
| 技术方案 | `docs/02-技术方案.md` |
| 任务清单 | `docs/03-任务清单.md` |
| 开发进度 | `docs/04-开发进度.md` |
| 架构决策 | `docs/adr/` |

## 关键约束

1. **不要修改 `pyproject.toml` 或 `package.json`，除非确认是新依赖**
2. **所有 API 响应必须符合统一格式 `{code: 0, data: ..., message: "success"}`**
3. **不要上传用户数据到外部服务** — 数据 100% 本地存储
4. **不要执行数据库迁移** — 首次启动自动建表
5. **新建文件时必须同步编写对应的测试文件**

## 当前开发状态

- **当前阶段**：项目启动（文档编制完成，待开始开发）
- **已完成**：项目启动文档、需求文档、技术方案、任务清单
- **进行中**：无
- **下一步**：Task 1.1 项目脚手架搭建

## 常见问题速查

| 问题 | 答案/位置 |
|------|-----------|
| 数据库在哪？ | `data/novelvis.db`（SQLite） |
| 怎么启动后端？ | `cd backend && uv run uvicorn src.api.main:app --reload` |
| 怎么启动前端？ | `cd frontend && npm run dev` |
| 怎么启动桌面端？ | `cd desktop && npm run tauri dev` |
| API 文档在哪？ | `http://localhost:8000/docs`（Swagger） |
| LLM 配置在哪？ | 环境变量 `LLM_PROVIDER`, `OLLAMA_BASE_URL`, `OPENAI_API_KEY` |
