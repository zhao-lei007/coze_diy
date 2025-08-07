#!/bin/bash

# Parse command line arguments
SERVICE=${1:-coze-server}
LINES=${2:-50}

echo "📋 Showing last $LINES lines of logs for: $SERVICE"
echo "================================"
echo ""

if [ "$SERVICE" == "all" ]; then
    # Show logs from all services
    for service in coze-server coze-mysql coze-redis coze-elasticsearch coze-minio coze-milvus coze-nsqd coze-etcd; do
        if docker ps -a | grep -q $service; then
            echo "--- $service ---"
            docker logs $service --tail 10 2>&1
            echo ""
        fi
    done
else
    # Show logs from specific service
    docker logs $SERVICE --tail $LINES 2>&1
fi

echo ""
echo "💡 Usage:"
echo "   ./coze-logs.sh              # Show coze-server logs (default)"
echo "   ./coze-logs.sh all          # Show logs from all services"
echo "   ./coze-logs.sh coze-mysql   # Show MySQL logs"
echo "   ./coze-logs.sh coze-server 100  # Show last 100 lines"