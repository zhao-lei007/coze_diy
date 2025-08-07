#!/bin/bash

echo "🛑 Stopping Coze Studio services..."

# Stop all Coze containers
docker stop coze-server coze-nsqd coze-nsqadmin coze-nsqlookupd coze-milvus coze-redis coze-minio coze-mysql coze-elasticsearch coze-etcd 2>/dev/null

echo "✅ All Coze Studio services have been stopped."
echo ""
echo "To start again, run: ./coze-start.sh"