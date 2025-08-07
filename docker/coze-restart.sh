#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🔄 Restarting Coze Studio services..."
echo ""

# Stop services
./coze-stop.sh

echo ""
sleep 2

# Start services
./coze-start.sh