# llm-app-learning

大模型应用开发 · 学习与项目仓库。

记录从零开始转向大模型应用开发的全过程：每日练习、踩坑记录、以及三个实战项目的迭代版本。

---

## 目标

| 项目 | 内容 |
|---|---|
| **方向** | 大模型应用开发 / Agent 开发 / AI 交付-FDE |
| **目标城市** | 深圳 |
| **时间节点** | 2027 年 5 月底完成准备，6 月开始投递 |

---

## 背景

2023 年本科毕业于重庆邮电大学（信息与计算科学），毕业后从事销售 / 运营类工作 3.5 年。

2026 年 11 月起系统学习大模型应用开发，目标转向技术岗。

---

## 学习路线

| 阶段 | 时间 | 内容 |
|---|---|---|
| **A 工程地基** | 2026.11 – 2027.01 | Python 工程化 / Linux / Docker / FastAPI / 部署上线 |
| **B RAG 核心** | 2027.01 – 2027.03 | BM25 / Embedding / 向量库 / 混合检索 / 评测体系 |
| **C 项目一** | 2027.03 – 2027.04 | 跨境电商客服知识库 RAG |
| **D 收尾** | 2027.04 – 2027.05 | 简历与面试准备 |
| **E 项目二** | 2027.05 | MCP 多工具运营 Agent |

每日投入 2–4 小时，每日提交。

---

## 仓库结构

```
llm-app-learning/
├── stage-a-foundation/     # A 阶段：工程地基练习
├── project-1-rag/          # 项目一：跨境电商客服 RAG
├── project-2-agent/        # 项目二：MCP 运营 Agent
├── notes/                  # 学习笔记与踩坑记录
└── README.md
```

> 目录会随阶段推进逐步创建。

---

## 技术栈

**语言与框架**
- Python 3.12 / FastAPI / Pydantic / asyncio

**大模型**
- DeepSeek / 通义千问 / GLM（OpenAI 兼容接口）
- Prompt 与上下文工程、Function Calling、MCP 协议

**RAG**
- BM25 + 向量混合检索（RRF）
- BGE 系列 Embedding / Reranker
- pgvector / Qdrant

**工程与部署**
- Docker / Docker Compose / Nginx / HTTPS
- Linux / Git

---

## 进度

- [x] 环境搭建（Python、uv、Git、GitHub）
- [ ] A 阶段：工程地基
- [ ] B 阶段：RAG 核心
- [ ] 项目一：跨境电商客服 RAG
- [ ] 项目二：MCP 运营 Agent

---

## 说明

本仓库为个人学习记录，代码以可运行、可复现为目标，附带踩坑说明。

阶段完成后会补充对应的 README 与评测报告。
