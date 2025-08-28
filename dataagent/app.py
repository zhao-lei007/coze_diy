"""
FastAPI 数据分析服务主应用
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, Body
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
import uvicorn
import os
import tempfile
import uuid
from typing import List, Dict, Any
import pandas as pd

import base64
import httpx

from models import (
    UploadResponse, SQLQueryRequest, AnalysisRequest, ReportRequest,
    ReportResponse, ErrorResponse, HealthResponse, AnalysisResult,
    ChartConfig, UploadJSONRequest
)
from parsers import DataParser
from profiler import DataProfiler
from sql_guard import SQLGuard
from charts import ChartGenerator

# 创建 FastAPI 应用
app = FastAPI(
    title="数据分析智能体 API",
    description="为 Coze 平台提供数据分析服务的 FastAPI 后端",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 添加 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局实例
data_parser = DataParser()
data_profiler = DataProfiler()
sql_guard = SQLGuard()
chart_generator = ChartGenerator()

# 存储上传的文件信息
uploaded_files: Dict[str, Dict[str, Any]] = {}


def custom_openapi():
    """自定义 OpenAPI 规范生成，确保与 Coze 插件系统兼容"""
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="数据分析智能体 API",
        version="1.0.0",
        description="为 Coze 平台提供数据分析服务的 FastAPI 后端",
        routes=app.routes,
        openapi_version="3.0.2"  # 使用 3.0.2 版本确保兼容性
    )

    # 修复 nullable 字段的兼容性问题
    def fix_nullable_fields(schema_dict):
        """递归修复 schema 中的 nullable 字段"""
        if isinstance(schema_dict, dict):
            # 处理 anyOf 中包含 null 的情况
            if "anyOf" in schema_dict:
                any_of = schema_dict["anyOf"]

                # 检查是否包含 null 类型
                has_null = False
                non_null_schemas = []

                for item in any_of:
                    if isinstance(item, dict):
                        if item.get("type") == "null":
                            has_null = True
                        else:
                            non_null_schemas.append(item)

                # 如果有 null 类型，进行转换
                if has_null:
                    if len(non_null_schemas) == 1:
                        # 简单情况：[type, null] -> type + nullable
                        schema_dict.clear()
                        schema_dict.update(non_null_schemas[0])
                        schema_dict["nullable"] = True
                    elif len(non_null_schemas) > 1:
                        # 复杂情况：[type1, type2, null] -> anyOf[type1, type2] + nullable
                        schema_dict["anyOf"] = non_null_schemas
                        schema_dict["nullable"] = True

            # 递归处理所有嵌套的字典
            for key, value in schema_dict.items():
                if isinstance(value, dict):
                    fix_nullable_fields(value)
                elif isinstance(value, list):
                    for item in value:
                        if isinstance(item, dict):
                            fix_nullable_fields(item)

    # 修复 components/schemas 中的所有 schema
    if "components" in openapi_schema and "schemas" in openapi_schema["components"]:
        for schema_name, schema_def in openapi_schema["components"]["schemas"].items():
            fix_nullable_fields(schema_def)

    app.openapi_schema = openapi_schema
    return app.openapi_schema


# 设置自定义 OpenAPI 生成函数
app.openapi = custom_openapi


@app.get("/", response_model=HealthResponse)
async def root():
    """根路径健康检查"""
    return HealthResponse(status="healthy", version="1.0.0")


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查端点"""
    return HealthResponse(status="healthy", version="1.0.0")


@app.post("/upload", response_model=UploadResponse)
async def upload_file_json(req: UploadJSONRequest = Body(...)):
    """
    上传数据文件（JSON 方式）
    - 支持两种输入方式：
      1) file_base64: Base64 编码的文件内容（优先）
      2) file_url: 文件下载 URL（若未提供 base64，则尝试从 URL 拉取）
    """
    try:
        file_id = str(uuid.uuid4())

        # 准备数据内容
        content: bytes
        if req.file_base64:
            try:
                content = base64.b64decode(req.file_base64)
            except Exception:
                raise HTTPException(status_code=400, detail="file_base64 不是合法的 Base64 编码")
        elif req.file_url:
            try:
                # 同 Docker 网络内，允许自签名证书，避免本地调试阻塞
                resp = httpx.get(str(req.file_url), verify=False, timeout=30)
                resp.raise_for_status()
                content = resp.content
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"无法从 file_url 拉取文件: {e}")
        else:
            raise HTTPException(status_code=400, detail="file_base64 或 file_url 至少提供一个")

        # 将内容保存到临时文件
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=f"_{req.filename}")
        temp_file.write(content)
        temp_file.close()

        # 解析文件并生成信息
        df = data_parser.parse_file(temp_file.name)
        file_size = len(content)
        schema = data_parser.generate_schema(df, file_size)
        statistics = data_profiler.generate_statistics(df)
        data_profiler.create_temp_database(file_id, df)

        uploaded_files[file_id] = {
            'filename': req.filename,
            'temp_path': temp_file.name,
            'dataframe': df,
            'schema': schema,
            'statistics': statistics
        }

        return UploadResponse(
            file_id=file_id,
            filename=req.filename,
            schema=schema,
            statistics=statistics,
            message=f"文件 {req.filename} 上传成功，包含 {len(df)} 行数据"
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"文件上传失败: {str(e)}")


@app.post("/query/sql", response_model=AnalysisResult)
async def execute_sql_query(request: SQLQueryRequest):
    """
    执行 SQL 查询
    """
    try:
        # 检查文件是否存在
        if request.file_id not in uploaded_files:
            raise HTTPException(status_code=404, detail="文件不存在")

        # SQL 安全检查
        is_safe, error_msg = sql_guard.validate_sql(request.sql)
        if not is_safe:
            raise HTTPException(status_code=400, detail=f"SQL 安全检查失败: {error_msg}")

        # 清理 SQL
        clean_sql = sql_guard.sanitize_sql(request.sql)

        # 执行查询
        result_df = data_profiler.execute_sql(request.file_id, clean_sql)

        # 转换结果为字典列表
        result_data = result_df.to_dict('records')

        # 生成摘要
        summary = data_profiler.get_data_summary(result_df)

        return AnalysisResult(
            data=result_data,
            charts=[],
            summary=summary
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询执行失败: {str(e)}")


@app.post("/query/declarative", response_model=AnalysisResult)
async def execute_declarative_operations(request: AnalysisRequest):
    """
    执行声明式操作
    """
    try:
        # 检查文件是否存在
        if request.file_id not in uploaded_files:
            raise HTTPException(status_code=404, detail="文件不存在")

        # 执行声明式操作
        result_df = data_profiler.execute_declarative_operations(
            request.file_id, request.operations
        )

        # 转换结果为字典列表
        result_data = result_df.to_dict('records')

        # 生成摘要
        summary = data_profiler.get_data_summary(result_df)

        return AnalysisResult(
            data=result_data,
            charts=[],
            summary=summary
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"操作执行失败: {str(e)}")


@app.post("/chart/generate")
async def generate_chart(file_id: str, config: ChartConfig):
    """
    生成图表
    """
    try:
        # 检查文件是否存在
        if file_id not in uploaded_files:
            raise HTTPException(status_code=404, detail="文件不存在")

        df = uploaded_files[file_id]['dataframe']

        # 生成图表
        chart_uri = chart_generator.generate_chart(df, config)

        return {"chart_uri": chart_uri}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"图表生成失败: {str(e)}")


@app.get("/chart/suggestions/{file_id}")
async def get_chart_suggestions(file_id: str):
    """
    获取图表建议
    """
    try:
        # 检查文件是否存在
        if file_id not in uploaded_files:
            raise HTTPException(status_code=404, detail="文件不存在")

        df = uploaded_files[file_id]['dataframe']

        # 获取图表建议
        suggestions = chart_generator.auto_suggest_charts(df)

        return {"suggestions": suggestions}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取图表建议失败: {str(e)}")


@app.post("/report/generate", response_model=ReportResponse)
async def generate_report(request: ReportRequest):
    """
    生成分析报告
    """
    try:
        # 检查文件是否存在
        if request.file_id not in uploaded_files:
            raise HTTPException(status_code=404, detail="文件不存在")

        file_info = uploaded_files[request.file_id]
        df = file_info['dataframe']

        # 执行分析
        if request.analysis_type == "sql":
            # SQL 查询
            sql_query = request.query_or_operations
            is_safe, error_msg = sql_guard.validate_sql(sql_query)
            if not is_safe:
                raise HTTPException(status_code=400, detail=f"SQL 安全检查失败: {error_msg}")

            clean_sql = sql_guard.sanitize_sql(sql_query)
            result_df = data_profiler.execute_sql(request.file_id, clean_sql)
        else:
            # 声明式操作
            result_df = data_profiler.execute_declarative_operations(
                request.file_id, request.query_or_operations
            )

        # 生成图表
        charts = []
        for chart_config in request.chart_configs:
            try:
                chart_uri = chart_generator.generate_chart(result_df, chart_config)
                charts.append(chart_uri)
            except Exception as e:
                print(f"图表生成失败: {e}")

        # 生成 Markdown 报告
        report_markdown = _generate_markdown_report(
            file_info, result_df, charts, request.analysis_type
        )

        return ReportResponse(
            report_markdown=report_markdown,
            file_id=request.file_id
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"报告生成失败: {str(e)}")


@app.get("/files")
async def list_uploaded_files():
    """
    列出已上传的文件
    """
    files = []
    for file_id, info in uploaded_files.items():
        files.append({
            "file_id": file_id,
            "filename": info['filename'],
            "rows": len(info['dataframe']),
            "columns": len(info['dataframe'].columns)
        })
    return {"files": files}


@app.delete("/files/{file_id}")
async def delete_file(file_id: str):
    """
    删除上传的文件
    """
    if file_id not in uploaded_files:
        raise HTTPException(status_code=404, detail="文件不存在")

    # 清理临时文件和数据库
    file_info = uploaded_files[file_id]
    if os.path.exists(file_info['temp_path']):
        os.unlink(file_info['temp_path'])

    data_profiler.cleanup_temp_database(file_id)
    del uploaded_files[file_id]

    return {"message": "文件删除成功"}


def _generate_markdown_report(file_info, result_df, charts, analysis_type):
    """生成 Markdown 格式的报告"""
    report_parts = []

    # 标题
    report_parts.append(f"# 数据分析报告")
    report_parts.append(f"**文件名**: {file_info['filename']}")
    report_parts.append(f"**分析类型**: {analysis_type}")
    report_parts.append("")

    # 数据概览
    report_parts.append("## 数据概览")
    report_parts.append(f"- 总行数: {len(result_df)}")
    report_parts.append(f"- 总列数: {len(result_df.columns)}")
    report_parts.append("")

    # 数据样本
    if not result_df.empty:
        report_parts.append("## 数据样本")
        report_parts.append("```")
        report_parts.append(result_df.head().to_string())
        report_parts.append("```")
        report_parts.append("")

    # 图表
    if charts:
        report_parts.append("## 可视化图表")
        for i, chart_uri in enumerate(charts, 1):
            report_parts.append(f"### 图表 {i}")
            report_parts.append(f"![图表{i}]({chart_uri})")
            report_parts.append("")

    return "\n".join(report_parts)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        ssl_keyfile="/app/key.pem",
        ssl_certfile="/app/cert.pem"
    )
