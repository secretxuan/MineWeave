# MineWeave - AI工作流自动化平台

<div align="center">
  <img src="docs/logo.png" alt="MineWeave Logo" width="200">

  **开源、零代码的 AI 工作流自动化平台**

  [![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
  [![Python](https://img.shields.io/badge/Python-3.9+-green.svg)](https://www.python.org/)
  [![React](https://img.shields.io/badge/React-18-blue.svg)](https://reactjs.org/)
</div>

---

## ✨ 功能特性

- 🔀 **可视化工作流编辑器** - 拖拽式节点编排，所见即所得
- 🤖 **多模型支持** - 支持智谱GLM、OpenAI、Claude等主流LLM
- 📚 **知识库RAG** - 文档上传、向量检索、智能问答
- 🛠️ **丰富的节点类型** - LLM、条件、循环、HTTP、代码执行等
- 🚀 **一键部署** - Docker Compose 快速启动
- 🔐 **完整的用户系统** - 注册、登录、权限管理

## 🚀 快速开始

### 方式一：本地开发启动

```bash
# 1. 克隆项目
git clone https://github.com/yourusername/MineWeave.git
cd MineWeave

# 2. 安装后端依赖
cd backend
pip install -r requirements.txt

# 3. 初始化数据库
python -c "from app.core.database import init_db; init_db()"

# 4. 启动后端服务
uvicorn app.main:app --host 0.0.0.0 --port 8000

# 5. 新终端安装前端依赖
cd ../frontend
npm install

# 6. 启动前端服务
npm run dev
```

访问 http://localhost:3000 即可使用！

### 方式二：Docker 部署

```bash
# 一键启动
docker-compose up -d --build
```

访问 http://localhost 即可使用！

## 📖 使用指南

### 1. 注册账号

首次使用需要注册账号：
- 访问 http://localhost:3000/register
- 填写邮箱、用户名和密码

### 2. 创建工作流

1. 点击"新建工作流"
2. 从左侧节点面板拖拽节点到画布
3. 连接节点形成处理流程
4. 点击节点配置参数

### 3. 配置LLM节点

在LLM节点配置中：
- **模型**: 选择 glm-4 / glm-4-flash / glm-4-plus
- **系统提示词**: 定义AI角色和行为
- **用户提示词**: 使用 `{{variable}}` 插入变量
- **Temperature**: 控制输出随机性 (0-2)
- **最大Token**: 限制输出长度

### 4. 运行和调试

1. 点击"运行"按钮
2. 输入测试参数
3. 查看执行日志和结果

### 5. 发布为API

1. 进入"应用"页面
2. 创建新应用，关联工作流
3. 获取API Key和端点
4. 在其他系统中调用

## 🔧 节点类型

| 节点 | 图标 | 描述 |
|------|------|------|
| 开始 | ▶️ | 工作流入口，定义输入变量 |
| 结束 | ⏹️ | 工作流出口，定义输出 |
| LLM | 🤖 | 调用大语言模型 |
| 知识库检索 | 📚 | RAG向量检索 |
| 条件分支 | 🔀 | If-Else条件判断 |
| 循环 | 🔄 | 迭代处理数组 |
| 变量设置 | 📝 | 设置/修改变量 |
| HTTP请求 | 🌐 | 调用外部API |
| 代码执行 | 💻 | Python脚本执行 |

## 📡 API 文档

启动服务后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 常用API端点

```bash
# 用户注册
POST /api/users/register
{
  "email": "user@example.com",
  "username": "username",
  "password": "password"
}

# 用户登录
POST /api/users/login
{
  "email": "user@example.com",
  "password": "password"
}

# 创建工作流
POST /api/workflows
Authorization: Bearer <token>

# 执行工作流
POST /api/workflows/{id}/execute
Authorization: Bearer <token>
{
  "input_data": {"message": "你好"}
}

# 调用应用API
POST /api/apps/chat/{app_id}
Authorization: Bearer <api_key>
{
  "message": "你好"
}
```

## ⚙️ 配置

### 环境变量

创建 `.env` 文件：

```env
# 应用配置
APP_NAME=MineWeave
DEBUG=true

# 数据库
DATABASE_URL=sqlite:///./data/mineweave.db

# 智谱AI配置
ZHIPU_API_KEY=your_api_key
ZHIPU_MODEL=glm-4

# 安全密钥
SECRET_KEY=your_secret_key
JWT_SECRET_KEY=your_jwt_secret

# 文件存储
UPLOAD_DIR=./data/uploads
CHROMA_PERSIST_DIR=./data/chroma
```

## 🏗️ 项目结构

```
MineWeave/
├── backend/                 # Python FastAPI 后端
│   ├── app/
│   │   ├── api/            # API路由
│   │   ├── core/           # 核心配置
│   │   ├── models/         # 数据模型
│   │   ├── services/       # 业务逻辑
│   │   ├── nodes/          # 工作流节点
│   │   └── main.py         # 入口
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/               # React前端
│   ├── src/
│   │   ├── components/     # 组件
│   │   ├── pages/          # 页面
│   │   ├── stores/         # 状态管理
│   │   └── App.tsx
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🤝 贡献指南

欢迎贡献代码！请查看 [CONTRIBUTING.md](CONTRIBUTING.md)

## 📄 许可证

Apache License 2.0

---

**MineWeave** - 编织属于你自己的 AI 世界 🌟
