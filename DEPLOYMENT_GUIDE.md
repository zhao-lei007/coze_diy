# Coze Studio 部署指南

本文档详细说明了如何使用 Docker Compose 部署 Coze Studio 开源版，并配置 SiliconFlow 作为默认的 LLM 服务提供商。

## 目录

- [环境要求](#环境要求)
- [快速开始](#快速开始)
- [详细配置说明](#详细配置说明)
- [服务管理](#服务管理)
- [故障排查](#故障排查)
- [常见问题](#常见问题)

## 环境要求

- **系统要求**：最低 2 Core CPU，4 GB 内存
- **软件要求**：
  - Docker 20.10 或更高版本
  - Docker Compose v2.0 或更高版本
  - Git

## 快速开始

### 1. 克隆代码

```bash
git clone https://github.com/coze-dev/coze-studio.git
cd coze-studio
```

### 2. 配置模型服务

本项目默认使用 SiliconFlow 的 DeepSeek-R1 模型。执行以下步骤配置：

```bash
# 复制 SiliconFlow 模型配置模板
cp backend/conf/model/template/model_template_siliconflow.yaml backend/conf/model/siliconflow_deepseek_v3.yaml

# 编辑配置文件，设置以下字段：
# - id: 3001
# - meta.conn_config.api_key: YOUR_SILICONFLOW_API_KEY
# - meta.conn_config.model: Pro/deepseek-ai/DeepSeek-R1
```

### 3. 部署服务

```bash
cd docker
cp .env.example .env
docker compose --profile "*" up -d
```

首次部署需要下载多个 Docker 镜像（约 2-3GB），请耐心等待。

### 4. 访问服务

服务启动成功后，通过浏览器访问：http://localhost:8888

## 详细配置说明

### 模型配置

项目支持多种 LLM 服务提供商，默认配置使用 SiliconFlow：

**SiliconFlow 配置参数：**
- **Base URL**: https://api.siliconflow.cn/v1
- **API Key**: 需要从 SiliconFlow 获取（参见下方说明）
- **默认模型**: Pro/deepseek-ai/DeepSeek-R1

**获取 SiliconFlow API Key：**
1. 访问 [SiliconFlow 官网](https://siliconflow.cn)
2. 注册并登录账号
3. 在控制台获取 API Key

**支持的其他模型：**
- DeepSeek-V3
- DeepSeek-V2.5
- Qwen 系列模型
- GLM4 系列模型
- Yi 系列模型
- Mistral 系列模型
- LLaMA 3 系列模型

### Docker 环境变量配置

`docker/.env` 文件中的关键配置项：

```bash
# 服务地址配置（Docker 容器间通信使用容器名）
export MYSQL_HOST=mysql
export REDIS_ADDR=redis:6379
export MINIO_ENDPOINT=minio:9000
export ES_ADDR=http://elasticsearch:9200
export MQ_NAME_SERVER=nsqd:4150
export MILVUS_ADDR=milvus:19530

# 服务端口配置
export LISTEN_ADDR=":8888"
```

## 服务管理

### 启动和停止脚本

项目提供了便捷的管理脚本：

**启动服务：**
```bash
cd docker
./start.sh
```

**停止服务：**
```bash
cd docker
./stop.sh
```

### 手动管理命令

**启动所有服务：**
```bash
docker compose --profile "*" up -d
```

**停止所有服务：**
```bash
docker compose --profile "*" down
```

**查看服务状态：**
```bash
docker compose ps
```

**查看服务日志：**
```bash
# 查看所有服务日志
docker compose logs

# 查看特定服务日志
docker compose logs coze-server

# 实时查看日志
docker compose logs -f coze-server
```

**重启单个服务：**
```bash
docker compose restart coze-server
```

## 系统架构

Coze Studio 使用微服务架构，包含以下核心组件：

| 服务名称 | 用途 | 端口 |
|---------|------|------|
| coze-server | 主应用服务 | 8888 |
| mysql | 关系数据库 | 3306 |
| redis | 缓存服务 | 6379 |
| elasticsearch | 搜索引擎 | 9200 |
| milvus | 向量数据库 | 19530 |
| minio | 对象存储 | 9000 |
| nsq | 消息队列 | 4150 |

## 故障排查

### 常见问题及解决方案

#### 1. coze-server 无法启动

**问题**：容器启动后立即退出，日志显示连接 MySQL 失败

**原因**：环境变量中使用了 localhost 而非容器名

**解决方案**：
1. 确保 `.env` 文件中的服务地址使用容器名而非 localhost
2. 重新创建容器：
   ```bash
   docker compose --profile "*" down
   docker compose --profile "*" up -d
   ```

#### 2. 镜像下载缓慢

**问题**：Docker 镜像下载速度慢

**解决方案**：
- 配置 Docker 镜像加速器
- 使用国内镜像源
- 或耐心等待下载完成

#### 3. 端口冲突

**问题**：服务启动失败，提示端口已被占用

**解决方案**：
1. 检查端口占用：
   ```bash
   lsof -i :8888
   ```
2. 修改 `.env` 文件中的端口配置
3. 或停止占用端口的其他服务

### 查看详细日志

```bash
# 查看所有容器状态
docker compose ps -a

# 查看具体服务日志
docker logs coze-server --tail 100

# 检查服务健康状态
docker inspect coze-server | grep -A 10 Health
```

## 数据持久化

项目数据存储在 Docker 卷中，停止服务不会丢失数据：

- MySQL 数据：`docker_mysql-data` 卷
- MinIO 数据：`docker_minio-data` 卷
- Elasticsearch 数据：`docker_elasticsearch-data` 卷
- Milvus 数据：`docker_milvus-data` 卷

**注意**：使用 `docker compose down -v` 会删除所有数据卷，请谨慎操作。

## 更新说明

如需更新 Coze Studio：

1. 停止服务：
   ```bash
   cd docker
   ./stop.sh
   ```

2. 更新代码：
   ```bash
   git pull origin main
   ```

3. 重新启动服务：
   ```bash
   ./start.sh
   ```

## 安全建议

1. **生产环境**：请更改默认密码和 API Key
2. **网络隔离**：考虑将服务部署在内部网络
3. **定期备份**：定期备份 Docker 卷中的数据
4. **访问控制**：配置防火墙规则限制访问

## 相关资源

- [Coze Studio 官方文档](https://www.coze.cn/open/docs)
- [SiliconFlow API 文档](https://docs.siliconflow.cn)
- [Docker Compose 文档](https://docs.docker.com/compose/)

## 问题反馈

如遇到问题，请通过以下方式反馈：
- GitHub Issues: https://github.com/coze-dev/coze-studio/issues
- 飞书技术交流群（二维码见 README）

---

*最后更新：2025年1月31日*