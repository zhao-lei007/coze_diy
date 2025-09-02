#!/bin/bash

# 检查证书是否存在，如果不存在则生成
if [ ! -f "/app/cert.pem" ] || [ ! -f "/app/key.pem" ]; then
    echo "生成 SSL 证书..."
    
    # 生成私钥
    openssl genrsa -out /app/key.pem 2048
    
    # 生成证书
    openssl req -new -x509 -key /app/key.pem -out /app/cert.pem -days 365 \
        -subj "/CN=coze-dataagent" \
        -addext "subjectAltName=DNS:coze-dataagent,DNS:localhost,IP:127.0.0.1"
    
    echo "SSL 证书生成完成"
fi

# 启动应用
exec uvicorn app:app --host 0.0.0.0 --port 8000 --ssl-keyfile /app/key.pem --ssl-certfile /app/cert.pem --reload
