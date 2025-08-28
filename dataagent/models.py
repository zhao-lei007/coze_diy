"""
数据模型定义
"""
from typing import List, Dict, Any, Optional, Union
from pydantic import BaseModel, Field
from pydantic import AnyUrl

from enum import Enum


class DataType(str, Enum):
    """数据类型枚举"""
    INTEGER = "integer"
    FLOAT = "float"
    STRING = "string"
    BOOLEAN = "boolean"
    DATETIME = "datetime"
    OBJECT = "object"


class ColumnInfo(BaseModel):
    """列信息"""
    name: str = Field(..., description="列名")
    data_type: DataType = Field(..., description="数据类型")
    null_count: int = Field(..., description="空值数量")
    unique_count: int = Field(..., description="唯一值数量")
    sample_values: List[Any] = Field(..., description="样本值")


class DataSchema(BaseModel):
    """数据模式"""
    columns: List[ColumnInfo] = Field(..., description="列信息列表")
    row_count: int = Field(..., description="总行数")
    file_size: int = Field(..., description="文件大小（字节）")


class StatisticalSummary(BaseModel):
    """统计摘要"""
    column_name: str = Field(..., description="列名")
    count: int = Field(..., description="非空值数量")
    mean: Optional[float] = Field(None, description="平均值")
    std: Optional[float] = Field(None, description="标准差")
    min_value: Optional[Union[str, float]] = Field(None, description="最小值")
    max_value: Optional[Union[str, float]] = Field(None, description="最大值")
    percentile_25: Optional[float] = Field(None, description="25%分位数")
    percentile_50: Optional[float] = Field(None, description="50%分位数（中位数）")
    percentile_75: Optional[float] = Field(None, description="75%分位数")


class UploadResponse(BaseModel):
    """文件上传响应"""
    file_id: str = Field(..., description="文件ID")
    filename: str = Field(..., description="文件名")
    schema: DataSchema = Field(..., description="数据模式")
    statistics: List[StatisticalSummary] = Field(..., description="统计摘要")

class UploadJSONRequest(BaseModel):
    """JSON 上传请求：filename 必填，file_base64 与 file_url 二选一"""
    filename: str = Field(..., description="文件名")
    file_base64: Optional[str] = Field(None, description="base64 编码的文件内容")
    file_url: Optional[AnyUrl] = Field(None, description="文件下载 URL")



class SQLQueryRequest(BaseModel):
    """SQL查询请求"""
    file_id: str = Field(..., description="文件ID")
    sql: str = Field(..., description="SQL查询语句")


class DeclarativeOperation(BaseModel):
    """声明式操作"""
    operation: str = Field(..., description="操作类型")
    parameters: Dict[str, Any] = Field(..., description="操作参数")


class AnalysisRequest(BaseModel):
    """分析请求"""
    file_id: str = Field(..., description="文件ID")
    operations: List[DeclarativeOperation] = Field(..., description="操作列表")


class ChartConfig(BaseModel):
    """图表配置"""
    chart_type: str = Field(..., description="图表类型")
    x_column: Optional[str] = Field(None, description="X轴列名")
    y_column: Optional[str] = Field(None, description="Y轴列名")
    title: Optional[str] = Field(None, description="图表标题")
    width: int = Field(800, description="图表宽度")
    height: int = Field(600, description="图表高度")


class AnalysisResult(BaseModel):
    """分析结果"""
    data: List[Dict[str, Any]] = Field(..., description="结果数据")
    charts: List[str] = Field(default_factory=list, description="图表数据URI列表")
    summary: str = Field(..., description="结果摘要")


class ReportRequest(BaseModel):
    """报告生成请求"""
    file_id: str = Field(..., description="文件ID")
    analysis_type: str = Field(..., description="分析类型：sql 或 declarative")
    query_or_operations: Union[str, List[DeclarativeOperation]] = Field(..., description="SQL查询或声明式操作")
    chart_configs: List[ChartConfig] = Field(default_factory=list, description="图表配置")


class ReportResponse(BaseModel):
    """报告响应"""
    report_markdown: str = Field(..., description="Markdown格式的报告")
    file_id: str = Field(..., description="文件ID")


class ErrorResponse(BaseModel):
    """错误响应"""
    error: str = Field(..., description="错误信息")
    detail: Optional[str] = Field(None, description="详细错误信息")


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str = Field(..., description="服务状态")
    version: str = Field(..., description="服务版本")
