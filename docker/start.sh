#!/bin/bash
# 启动 Coze Studio 所有服务

echo "正在启动 Coze Studio 服务..."
echo "首次启动可能需要较长时间下载镜像，请耐心等待..."

# 启动所有服务
docker compose --profile "*" up -d

# 等待服务启动
echo ""
echo "等待服务启动中..."
sleep 10

# 检查服务状态
echo ""
echo "服务状态："
docker compose ps

# 检查主服务是否正常运行
if docker ps | grep -q coze-server; then
    echo ""
    echo "✅ Coze Studio 启动成功！"
    echo "🌐 访问地址: http://localhost:8888"
else
    echo ""
    echo "⚠️  coze-server 可能未正常启动，请检查日志："
    echo "docker logs coze-server"
fi