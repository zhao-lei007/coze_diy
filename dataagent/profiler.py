"""
数据剖析和统计分析
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from models import StatisticalSummary, DeclarativeOperation
import sqlite3
import tempfile
import os


class DataProfiler:
    """数据剖析器"""
    
    def __init__(self):
        self.temp_dbs = {}  # 存储临时数据库连接
    
    def generate_statistics(self, df: pd.DataFrame) -> List[StatisticalSummary]:
        """生成统计摘要"""
        statistics = []
        
        for column in df.columns:
            col_data = df[column]
            summary = StatisticalSummary(
                column_name=column,
                count=int(col_data.count())
            )
            
            # 数值型数据的统计
            if pd.api.types.is_numeric_dtype(col_data):
                summary.mean = float(col_data.mean()) if not col_data.empty else None
                summary.std = float(col_data.std()) if not col_data.empty else None
                summary.min_value = float(col_data.min()) if not col_data.empty else None
                summary.max_value = float(col_data.max()) if not col_data.empty else None
                
                # 分位数
                if not col_data.empty:
                    percentiles = col_data.quantile([0.25, 0.5, 0.75])
                    summary.percentile_25 = float(percentiles[0.25])
                    summary.percentile_50 = float(percentiles[0.5])
                    summary.percentile_75 = float(percentiles[0.75])
            else:
                # 非数值型数据
                summary.min_value = str(col_data.min()) if not col_data.empty else None
                summary.max_value = str(col_data.max()) if not col_data.empty else None
            
            statistics.append(summary)
        
        return statistics
    
    def create_temp_database(self, file_id: str, df: pd.DataFrame) -> str:
        """创建临时数据库"""
        # 创建临时数据库文件
        temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        temp_db.close()
        
        # 连接数据库并创建表
        conn = sqlite3.connect(temp_db.name)
        df.to_sql('data', conn, index=False, if_exists='replace')
        conn.close()
        
        # 存储数据库路径
        self.temp_dbs[file_id] = temp_db.name
        return temp_db.name
    
    def execute_sql(self, file_id: str, sql: str) -> pd.DataFrame:
        """执行SQL查询"""
        if file_id not in self.temp_dbs:
            raise ValueError(f"文件 {file_id} 不存在")
        
        db_path = self.temp_dbs[file_id]
        if not os.path.exists(db_path):
            raise ValueError(f"数据库文件不存在: {db_path}")
        
        try:
            conn = sqlite3.connect(db_path)
            result = pd.read_sql_query(sql, conn)
            conn.close()
            return result
        except Exception as e:
            raise ValueError(f"SQL执行错误: {str(e)}")
    
    def execute_declarative_operations(self, file_id: str, operations: List[DeclarativeOperation]) -> pd.DataFrame:
        """执行声明式操作"""
        if file_id not in self.temp_dbs:
            raise ValueError(f"文件 {file_id} 不存在")
        
        db_path = self.temp_dbs[file_id]
        conn = sqlite3.connect(db_path)
        df = pd.read_sql_query("SELECT * FROM data", conn)
        conn.close()
        
        for operation in operations:
            df = self._apply_operation(df, operation)
        
        return df
    
    def _apply_operation(self, df: pd.DataFrame, operation: DeclarativeOperation) -> pd.DataFrame:
        """应用单个操作"""
        op_type = operation.operation.lower()
        params = operation.parameters
        
        try:
            if op_type == 'filter':
                # 过滤操作
                column = params.get('column')
                operator = params.get('operator', '==')
                value = params.get('value')
                
                if operator == '==':
                    return df[df[column] == value]
                elif operator == '!=':
                    return df[df[column] != value]
                elif operator == '>':
                    return df[df[column] > value]
                elif operator == '<':
                    return df[df[column] < value]
                elif operator == '>=':
                    return df[df[column] >= value]
                elif operator == '<=':
                    return df[df[column] <= value]
                elif operator == 'in':
                    return df[df[column].isin(value)]
                elif operator == 'contains':
                    return df[df[column].str.contains(str(value), na=False)]
                
            elif op_type == 'select':
                # 选择列
                columns = params.get('columns', [])
                return df[columns]
                
            elif op_type == 'sort':
                # 排序
                column = params.get('column')
                ascending = params.get('ascending', True)
                return df.sort_values(by=column, ascending=ascending)
                
            elif op_type == 'group':
                # 分组聚合
                group_by = params.get('group_by', [])
                aggregations = params.get('aggregations', {})
                
                grouped = df.groupby(group_by)
                result = grouped.agg(aggregations).reset_index()
                
                # 扁平化列名
                if isinstance(result.columns, pd.MultiIndex):
                    result.columns = ['_'.join(col).strip() if col[1] else col[0] 
                                    for col in result.columns.values]
                
                return result
                
            elif op_type == 'limit':
                # 限制行数
                n = params.get('n', 100)
                return df.head(n)
                
            elif op_type == 'drop_null':
                # 删除空值
                columns = params.get('columns', None)
                if columns:
                    return df.dropna(subset=columns)
                else:
                    return df.dropna()
                    
            elif op_type == 'rename':
                # 重命名列
                mapping = params.get('mapping', {})
                return df.rename(columns=mapping)
                
            elif op_type == 'add_column':
                # 添加计算列
                column_name = params.get('name')
                expression = params.get('expression')
                
                # 简单的表达式计算
                if '+' in expression:
                    cols = [col.strip() for col in expression.split('+')]
                    df[column_name] = df[cols].sum(axis=1)
                elif '-' in expression:
                    cols = [col.strip() for col in expression.split('-')]
                    df[column_name] = df[cols[0]] - df[cols[1]]
                elif '*' in expression:
                    cols = [col.strip() for col in expression.split('*')]
                    df[column_name] = df[cols].prod(axis=1)
                elif '/' in expression:
                    cols = [col.strip() for col in expression.split('/')]
                    df[column_name] = df[cols[0]] / df[cols[1]]
                
                return df
                
            else:
                raise ValueError(f"不支持的操作类型: {op_type}")
                
        except Exception as e:
            raise ValueError(f"操作执行错误 ({op_type}): {str(e)}")
        
        return df
    
    def cleanup_temp_database(self, file_id: str):
        """清理临时数据库"""
        if file_id in self.temp_dbs:
            db_path = self.temp_dbs[file_id]
            if os.path.exists(db_path):
                os.unlink(db_path)
            del self.temp_dbs[file_id]
    
    def cleanup_all_temp_databases(self):
        """清理所有临时数据库"""
        for file_id in list(self.temp_dbs.keys()):
            self.cleanup_temp_database(file_id)
    
    def get_data_summary(self, df: pd.DataFrame) -> str:
        """获取数据摘要"""
        summary_parts = []
        
        # 基本信息
        summary_parts.append(f"数据集包含 {len(df)} 行，{len(df.columns)} 列")
        
        # 列信息
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        text_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        if numeric_cols:
            summary_parts.append(f"数值列: {', '.join(numeric_cols)}")
        if text_cols:
            summary_parts.append(f"文本列: {', '.join(text_cols)}")
        
        # 缺失值信息
        missing_info = df.isnull().sum()
        missing_cols = missing_info[missing_info > 0]
        if not missing_cols.empty:
            summary_parts.append(f"包含缺失值的列: {dict(missing_cols)}")
        
        return "\n".join(summary_parts)
