#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 Starting Coze Studio services..."
echo ""

# Start infrastructure services first
echo "Starting infrastructure services..."
docker start coze-etcd coze-mysql coze-redis coze-minio coze-elasticsearch 2>/dev/null

# Wait for infrastructure to be ready
echo "Waiting for infrastructure services to be healthy..."
sleep 5

# Start message queue
echo "Starting message queue services..."
docker start coze-nsqlookupd coze-nsqd coze-nsqadmin 2>/dev/null
sleep 3

# Start vector database
echo "Starting vector database..."
docker start coze-milvus 2>/dev/null
sleep 3

# Start main application
echo "Starting Coze server..."
docker start coze-server 2>/dev/null

# Check status
echo ""
echo "✅ Checking service status..."
echo ""
docker ps --format "table {{.Names}}\t{{.Status}}" | grep coze

echo ""
echo "🌐 Coze Studio is available at: http://localhost:8888/"
echo ""
echo "📝 Login credentials:"
echo "   Username: zhaol07"
echo "   Email: zhaol07@qq.com"