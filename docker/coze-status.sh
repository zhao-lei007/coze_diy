#!/bin/bash

echo "📊 Coze Studio Service Status"
echo "================================"
echo ""

# Check if services are running
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | grep -E "NAMES|coze" || echo "No Coze services are running"

echo ""
echo "📈 Resource Usage:"
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}" | grep -E "NAME|coze"

echo ""
echo "💾 Disk Usage:"
docker ps -s --format "table {{.Names}}\t{{.Size}}" | grep -E "NAMES|coze"

echo ""
if docker ps | grep -q coze-server; then
    echo "✅ Coze Studio is running at: http://localhost:8888/"
else
    echo "❌ Coze Studio is not running. Use ./coze-start.sh to start it."
fi