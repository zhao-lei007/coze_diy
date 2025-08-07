#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 Starting Coze Studio from scratch..."
echo ""

# Check if containers exist
if docker ps -a | grep -q coze; then
    echo "⚠️  Found existing Coze containers. Removing them first..."
    docker rm -f $(docker ps -a | grep coze | awk '{print $1}') 2>/dev/null
    echo ""
fi

echo "📦 Starting all services with docker-compose..."
docker compose --profile "*" up -d

# Wait for services to be ready
echo ""
echo "⏳ Waiting for services to initialize..."
sleep 10

# Start the main server with proper configuration
echo ""
echo "🚀 Starting Coze server with configuration..."
docker rm -f coze-server 2>/dev/null
docker run -d \
    --name coze-server \
    --network docker_coze-network \
    --env-file .env.docker.fixed \
    -p 8888:8888 \
    -v $(pwd)/../backend/static:/app/resources/static \
    docker-coze-server:latest \
    /app/bootstrap.sh

echo ""
echo "✅ All services started!"
echo ""

# Show status
./coze-status.sh

echo ""
echo "🎉 Coze Studio is ready at: http://localhost:8888/"