# 数据分析智能体 API

基于 FastAPI 的数据分析后端服务，为 Coze 平台提供强大的数据分析能力。

## 功能特性

### 📁 文件上传与解析
- 支持多种数据格式：CSV/TSV、XLSX、JSON/NDJSON、Parquet、ZIP/GZ
- 自动数据类型推断和模式生成
- 提供详细的统计摘要信息

### 🔍 数据分析
- **SQL 查询**：支持安全的 SELECT 查询操作
- **声明式操作**：提供过滤、排序、分组等高级数据操作
- **SQL 安全防护**：防止 SQL 注入和危险操作

### 📊 图表生成
- 支持多种图表类型：柱状图、折线图、散点图、直方图、箱线图、饼图、热力图、小提琴图
- 生成 data URI 格式的图表，可直接嵌入报告
- 智能图表推荐功能

### 📋 报告生成
- 自动生成 Markdown 格式的分析报告
- 集成数据表格和可视化图表
- 支持 SQL 和声明式两种分析方式

## 快速开始

### 本地运行

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 启动服务：
```bash
python app.py
```

3. 访问 API 文档：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Docker 运行

在项目根目录下运行：
```bash
cd docker
docker-compose up dataagent --build
```

## API 使用示例

### 1. 上传文件
```bash
curl -X POST "http://localhost:8000/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@your_data.csv"
```

### 2. SQL 查询
```bash
curl -X POST "http://localhost:8000/query/sql" \
  -H "Content-Type: application/json" \
  -d '{
    "file_id": "your-file-id",
    "sql": "SELECT * FROM data WHERE age > 25"
  }'
```

### 3. 声明式操作
```bash
curl -X POST "http://localhost:8000/query/declarative" \
  -H "Content-Type: application/json" \
  -d '{
    "file_id": "your-file-id",
    "operations": [
      {
        "operation": "filter",
        "parameters": {
          "column": "age",
          "operator": ">",
          "value": 25
        }
      }
    ]
  }'
```

### 4. 生成图表
```bash
curl -X POST "http://localhost:8000/chart/generate?file_id=your-file-id" \
  -H "Content-Type: application/json" \
  -d '{
    "chart_type": "bar",
    "x_column": "city",
    "y_column": "salary",
    "title": "各城市薪资对比"
  }'
```

### 5. 生成报告
```bash
curl -X POST "http://localhost:8000/report/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "file_id": "your-file-id",
    "analysis_type": "sql",
    "query_or_operations": "SELECT city, AVG(salary) as avg_salary FROM data GROUP BY city",
    "chart_configs": [
      {
        "chart_type": "bar",
        "x_column": "city",
        "y_column": "avg_salary",
        "title": "各城市平均薪资"
      }
    ]
  }'
```

## 支持的操作类型

### 声明式操作
- `filter`: 数据过滤
- `select`: 列选择
- `sort`: 数据排序
- `group`: 分组聚合
- `limit`: 限制行数
- `drop_null`: 删除空值
- `rename`: 重命名列
- `add_column`: 添加计算列

### 图表类型
- `bar`: 柱状图
- `line`: 折线图
- `scatter`: 散点图
- `histogram`: 直方图
- `box`: 箱线图
- `pie`: 饼图
- `heatmap`: 热力图
- `violin`: 小提琴图

## 安全特性

- SQL 查询安全检查，防止 SQL 注入
- 只允许 SELECT 查询操作
- 限制访问系统表和元数据
- 查询复杂度限制

## Coze 插件集成

1. 获取 OpenAPI 规范：
```bash
curl http://localhost:8000/openapi.json > dataagent-openapi.json
```

2. 在 Coze 插件管理中导入 OpenAPI 文件

3. 配置服务地址：`http://dataagent:8000`（Docker 环境）或 `http://localhost:8000`（本地环境）

## 技术栈

- **FastAPI**: 现代、快速的 Web 框架
- **Pandas**: 数据处理和分析
- **Matplotlib/Seaborn**: 数据可视化
- **Plotly**: 交互式图表
- **SQLite**: 临时数据存储
- **SQLParse**: SQL 解析和安全检查

## 许可证

本项目采用 MIT 许可证。
