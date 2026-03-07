#!/bin/bash

# MineWeave 快速启动脚本

echo "🚀 启动 MineWeave..."

# 创建数据目录
mkdir -p backend/data/uploads backend/data/chroma

# 启动后端
echo "📦 启动后端服务..."
cd backend
pip3 install -r requirements.txt -q
python3 -c "from app.core.database import init_db; init_db(); print('✅ 数据库初始化完成')"
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

# 等待后端启动
sleep 3

# 启动前端
echo "🎨 启动前端服务..."
cd frontend
npm install -q
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "✨ MineWeave 启动完成!"
echo ""
echo "📍 访问地址:"
echo "   前端: http://localhost:3000"
echo "   后端: http://localhost:8000"
echo "   API文档: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

# 等待子进程
wait
