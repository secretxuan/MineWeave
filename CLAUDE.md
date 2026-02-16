# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目简介

MineWeave 是一个**开源、零代码的 AI 工作流自动化平台**，支持可视化拖拽编排 AI 工作流。

**技术栈**:
- 后端: Python 3.11+ / FastAPI / SQLAlchemy / ChromaDB / LangChain
- 前端: React 18 / TypeScript / Vite / Ant Design / ReactFlow / Zustand
- LLM: 智谱 GLM (可扩展支持 OpenAI、Claude 等)
- 部署: Docker / Docker Compose

## 探索项目

### 后端架构 (backend/)

```
backend/app/
├── api/           # API 路由 (users, auth, workflows, knowledge, apps, nodes)
├── core/          # 核心配置 (config.py, database.py, security.py)
├── models/        # SQLAlchemy 模型 和 Pydantic Schemas
├── services/      # 业务逻辑层
│   ├── workflow_engine.py   # 工作流执行引擎（核心）
│   ├── workflow_service.py  # 工作流 CRUD
│   ├── knowledge_service.py # 知识库管理
│   ├── llm_service.py       # LLM 调用
│   └── user_service.py      # 用户管理
├── nodes/         # 工作流节点实现
│   ├── base.py              # 节点基类
│   ├── llm_node.py          # LLM 节点
│   ├── knowledge_node.py    # 知识库检索节点
│   ├── condition_node.py    # 条件分支节点
│   ├── loop_node.py         # 循环节点
│   ├── variable_node.py     # 变量设置节点
│   ├── http_node.py         # HTTP 请求节点
│   ├── code_node.py         # 代码执行节点
│   └── start_end_nodes.py   # 开始/结束节点
└── main.py        # FastAPI 应用入口
```

### 前端架构 (frontend/)

```
frontend/src/
├── pages/         # 页面组件
│   ├── WorkflowEditor.tsx   # 工作流可视化编辑器（核心页面）
│   ├── Apps.tsx             # 应用管理
│   ├── KnowledgeBases.tsx   # 知识库管理
│   ├── Dashboard.tsx        # 仪表盘
│   ├── Login.tsx / Register.tsx
├── stores/        # Zustand 状态管理
│   ├── workflowStore.ts     # 工作流状态（nodes, edges, variables）
│   └── authStore.ts         # 认证状态
├── components/    # 通用组件
├── utils/         # 工具函数
│   └── api.ts               # Axios 封装
└── App.tsx        # 路由配置
```

### 工作流核心概念

1. **节点 (Node)**: 工作流的基本处理单元，每个节点继承 `BaseNode` 基类
2. **工作流图 (Graph)**: 由 nodes 和 edges 组成的 DAG（有向无环图）
3. **执行上下文 (Context)**: 节点间通过 context 传递数据，支持变量插值 `{{variable}}`
4. **工作流引擎 (WorkflowEngine)**: 拓扑排序执行节点，记录执行日志

## 开发

### 环境准备

```bash
# 后端
cd backend
cp .env.example .env   # 配置环境变量（如果没有 .env.example，参考 README.md）
pip install -r requirements.txt
python -c "from app.core.database import init_db; init_db()"  # 初始化数据库

# 前端
cd frontend
npm install
```

### 本地开发启动

**方式一: 分别启动（推荐用于调试）**
```bash
# 终端1 - 后端
cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 终端2 - 前端
cd frontend && npm run dev
```

**方式二: 一键启动脚本**
```bash
./start.sh
```

访问地址:
- 前端: http://localhost:3000
- 后端 API: http://localhost:8000
- API 文档: http://localhost:8000/docs

### 开发命令

```bash
# 前端
cd frontend
npm run dev      # 开发服务器
npm run build    # 生产构建
npm run preview  # 预览构建结果

# 后端
cd backend
uvicorn app.main:app --reload  # 开发模式（热重载）
```

## 测试

### 手动测试

1. **API 测试**: 访问 http://localhost:8000/docs 使用 Swagger UI
2. **工作流测试**: 在 WorkflowEditor 页面点击"运行"按钮，查看执行日志

### 验证检查点

- [ ] 后端启动成功，访问 `/health` 返回 `{"status": "healthy"}`
- [ ] 前端启动成功，页面正常渲染
- [ ] 用户注册/登录功能正常
- [ ] 工作流创建、编辑、保存功能正常
- [ ] 工作流执行功能正常（至少测试一个包含 LLM 节点的工作流）
- [ ] 知识库上传和检索功能正常

## 部署

### Docker 部署（推荐）

```bash
# 构建并启动
docker-compose up -d --build

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

访问地址:
- 应用: http://localhost (nginx 代理前端 + API)
- API 文档: http://localhost:8000/docs

### 部署前检查

确保 `docker-compose.yml` 中的敏感配置已正确设置:
- `ZHIPU_API_KEY`: 智谱 AI API Key
- `SECRET_KEY`: 应用密钥
- `JWT_SECRET_KEY`: JWT 签名密钥

**重要**: 生产环境请勿在 `docker-compose.yml` 中硬编码敏感信息，应使用环境变量或 secrets。

## 部署后验证

1. **健康检查**
   ```bash
   curl http://localhost/health        # 前端代理
   curl http://localhost:8000/health   # 后端直连
   ```

2. **功能验证**
   - [ ] 访问 http://localhost 页面正常加载
   - [ ] 用户注册/登录成功
   - [ ] 创建测试工作流并执行成功
   - [ ] 知识库功能正常（如需要）

3. **日志检查**
   ```bash
   docker-compose logs backend   # 查看后端日志
   docker-compose logs frontend  # 查看前端日志（nginx）
   ```

## 交付前最终检查

- [ ] 所有功能测试通过
- [ ] 敏感信息已从代码中移除（API Key、密码等）
- [ ] `.gitignore` 配置正确，未提交 `node_modules`、`.env`、日志、数据库等文件
- [ ] README.md 文档更新完整
- [ ] Docker 构建和部署测试通过
