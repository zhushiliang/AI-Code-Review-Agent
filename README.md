# 🛡️ AI Code Review Agent

> 基于多智能体协作的智能代码审查系统，自动检测安全漏洞、性能问题和代码质量。

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-yellow.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)
![React](https://img.shields.io/badge/React-18-61dafb.svg)
![Claude](https://img.shields.io/badge/Claude-Anthropic-orange.svg)

---

## 📖 项目简介

本项目是一个**智能代码审查系统**，通过多个专业 Agent 协作，自动分析代码的安全性、性能和质量，生成综合审查报告。

### 🎯 解决的核心痛点

1. **人工审查效率低**：代码审查耗时耗力，容易遗漏关键问题。
2. **审查维度单一**：人工审查难以同时覆盖安全、性能、质量多个维度。
3. **缺乏标准化**：不同审查者标准不一，结果难以量化。

### 🔗 核心逻辑流

```
用户提交代码
    ↓
Security Reviewer (安全审查) ──→ 检测 SQL 注入、XSS、硬编码密钥等
Performance Reviewer (性能审查) ──→ 分析复杂度、内存泄漏、I/O 优化
Quality Reviewer (质量审查) ──→ 评估命名规范、职责单一、错误处理
    ↓
Summary Reviewer (汇总) ──→ 整合三个维度，生成综合报告
    ↓
用户收到审查报告
```

---

## ✨ 主要功能

| 功能模块 | 说明 | 状态 |
|---------|------|------|
| 🛡️ 安全审查 | 检测 SQL 注入、XSS、CSRF、硬编码密钥等 | ✅ 已实现 |
| ⚡ 性能审查 | 分析时间/空间复杂度、内存泄漏、I/O 优化 | ✅ 已实现 |
| 📊 质量审查 | 评估命名规范、代码重复、错误处理 | ✅ 已实现 |
| 📝 综合报告 | 整合三个维度，输出评分和改进建议 | ✅ 已实现 |
| 🚀 SSE 流式 | 实时推送每个 Agent 的审查过程 | ✅ 已实现 |
| 💾 历史记录 | SQLite 存储审查历史 | ✅ 已实现 |
| 🎨 可视化界面 | 暗色主题，Agent 状态实时展示 | ✅ 已实现 |

---

## 🛠️ 技术栈

- **后端**: Python 3.10+ / FastAPI / SQLAlchemy / Anthropic SDK
- **前端**: React 18 / TypeScript / Tailwind CSS
- **AI 引擎**: Anthropic Claude (支持自定义模型)
- **数据库**: SQLite (开箱即用)
- **通信**: SSE (Server-Sent Events)

---

## 🚀 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- Anthropic API Key

### 安装步骤

```bash
# 1. 克隆仓库
git clone https://github.com/zhushiliang/AI-Code-Review-Agent.git
cd AI-Code-Review-Agent

# 2. 配置环境变量
cd backend
cp .env.example .env
# 编辑 .env 填入 ANTHROPIC_API_KEY

# 3. 安装后端依赖
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 4. 启动后端
uvicorn main:app --reload --port 8000

# 5. 安装前端依赖（新终端）
cd ../frontend
npm install

# 6. 启动前端
npm run dev
```

访问 http://localhost:3000 即可体验。

---

## 📁 项目结构

```
AI-Code-Review-Agent/
├── backend/
│   ├── agents/                 # 审查 Agent
│   │   ├── __init__.py
│   │   ├── base.py             # Agent 基类
│   │   ├── security.py         # 安全审查 Agent
│   │   ├── performance.py      # 性能审查 Agent
│   │   ├── quality.py          # 质量审查 Agent
│   │   └── summary.py          # 汇总 Agent
│   ├── engine/                 # 核心引擎
│   │   ├── __init__.py
│   │   ├── llm.py              # Anthropic Claude API
│   │   ├── message_bus.py      # 消息总线
│   │   └── workflow.py         # 审查工作流
│   ├── api/
│   │   ├── __init__.py
│   │   └── review.py           # 审查 API（含 SSE）
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.tsx             # 主界面
│   │   ├── main.tsx
│   │   └── styles/index.css
│   ├── index.html
│   └── package.json
├── README.md
├── LICENSE
└── .gitignore
```

---

## 🔧 API 文档

启动后端后访问 http://localhost:8000/docs 查看 Swagger 文档。

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/review` | 提交代码审查（支持 SSE 流式） |
| GET | `/api/review/history` | 获取审查历史 |
| GET | `/api/agents` | 获取 Agent 列表 |

---

## 📄 开源协议

本项目采用 MIT License 开源协议。
