#!/bin/bash
# 停止 Coze Studio 所有服务

echo "正在停止 Coze Studio 服务..."
docker compose --profile "*" down

echo "✅ Coze Studio 已停止"

# 显示所有容器状态
echo ""
echo "当前容器状态："
docker compose ps -a