#!/bin/bash

# MineWeave Docker 启动脚本

echo "🐳 使用 Docker 启动 MineWeave..."

# 构建并启动
docker-compose up -d --build

echo ""
echo "✨ MineWeave 启动完成!"
echo ""
echo "📍 访问地址:"
echo "   应用: http://localhost:3080"
echo "   API文档: http://localhost:8100/docs"
echo ""
echo "🛑 停止服务: docker-compose down"
echo ""
