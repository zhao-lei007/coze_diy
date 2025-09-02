"""
数据文件解析器
支持多种格式：CSV/TSV、XLSX、JSON/NDJSON、Parquet、ZIP/GZ
"""
import pandas as pd
import json
import zipfile
import gzip
import io
import os
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
import mimetypes
from models import DataType, ColumnInfo, DataSchema


class DataParser:
    """数据解析器"""
    
    def __init__(self):
        self.supported_formats = {
            'csv': self._parse_csv,
            'tsv': self._parse_tsv,
            'xlsx': self._parse_excel,
            'xls': self._parse_excel,
            'json': self._parse_json,
            'jsonl': self._parse_jsonl,
            'ndjson': self._parse_jsonl,
            'parquet': self._parse_parquet,
            'zip': self._parse_zip,
            'gz': self._parse_gz
        }
    
    def detect_file_type(self, file_path: str) -> str:
        """检测文件类型"""
        # 首先通过扩展名判断
        ext = Path(file_path).suffix.lower().lstrip('.')
        if ext in self.supported_formats:
            return ext

        # 使用 mimetypes 库检测文件类型
        try:
            mime_type, _ = mimetypes.guess_type(file_path)
            if mime_type:
                if 'csv' in mime_type or 'text/plain' in mime_type:
                    return 'csv'
                elif 'json' in mime_type:
                    return 'json'
                elif 'zip' in mime_type:
                    return 'zip'
                elif 'gzip' in mime_type:
                    return 'gz'
        except:
            pass

        return 'csv'  # 默认为 CSV
    
    def parse_file(self, file_path: str, file_type: Optional[str] = None) -> pd.DataFrame:
        """解析文件"""
        if file_type is None:
            file_type = self.detect_file_type(file_path)
        
        if file_type not in self.supported_formats:
            raise ValueError(f"不支持的文件格式: {file_type}")
        
        return self.supported_formats[file_type](file_path)
    
    def _parse_csv(self, file_path: str) -> pd.DataFrame:
        """解析 CSV 文件"""
        try:
            # 尝试不同的编码
            encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
            for encoding in encodings:
                try:
                    return pd.read_csv(file_path, encoding=encoding)
                except UnicodeDecodeError:
                    continue
            raise ValueError("无法解析 CSV 文件编码")
        except Exception as e:
            raise ValueError(f"CSV 解析错误: {str(e)}")
    
    def _parse_tsv(self, file_path: str) -> pd.DataFrame:
        """解析 TSV 文件"""
        try:
            encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
            for encoding in encodings:
                try:
                    return pd.read_csv(file_path, sep='\t', encoding=encoding)
                except UnicodeDecodeError:
                    continue
            raise ValueError("无法解析 TSV 文件编码")
        except Exception as e:
            raise ValueError(f"TSV 解析错误: {str(e)}")
    
    def _parse_excel(self, file_path: str) -> pd.DataFrame:
        """解析 Excel 文件"""
        try:
            return pd.read_excel(file_path)
        except Exception as e:
            raise ValueError(f"Excel 解析错误: {str(e)}")
    
    def _parse_json(self, file_path: str) -> pd.DataFrame:
        """解析 JSON 文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, list):
                return pd.DataFrame(data)
            elif isinstance(data, dict):
                return pd.DataFrame([data])
            else:
                raise ValueError("JSON 格式不支持")
        except Exception as e:
            raise ValueError(f"JSON 解析错误: {str(e)}")
    
    def _parse_jsonl(self, file_path: str) -> pd.DataFrame:
        """解析 JSONL/NDJSON 文件"""
        try:
            data = []
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        data.append(json.loads(line))
            return pd.DataFrame(data)
        except Exception as e:
            raise ValueError(f"JSONL 解析错误: {str(e)}")
    
    def _parse_parquet(self, file_path: str) -> pd.DataFrame:
        """解析 Parquet 文件"""
        try:
            return pd.read_parquet(file_path)
        except Exception as e:
            raise ValueError(f"Parquet 解析错误: {str(e)}")
    
    def _parse_zip(self, file_path: str) -> pd.DataFrame:
        """解析 ZIP 文件"""
        try:
            with zipfile.ZipFile(file_path, 'r') as zip_file:
                # 获取第一个文件
                file_names = zip_file.namelist()
                if not file_names:
                    raise ValueError("ZIP 文件为空")
                
                first_file = file_names[0]
                with zip_file.open(first_file) as f:
                    content = f.read()
                    
                # 根据文件扩展名解析
                ext = Path(first_file).suffix.lower().lstrip('.')
                if ext == 'csv':
                    return pd.read_csv(io.StringIO(content.decode('utf-8')))
                elif ext == 'json':
                    data = json.loads(content.decode('utf-8'))
                    return pd.DataFrame(data if isinstance(data, list) else [data])
                else:
                    # 尝试作为 CSV 解析
                    return pd.read_csv(io.StringIO(content.decode('utf-8')))
        except Exception as e:
            raise ValueError(f"ZIP 解析错误: {str(e)}")
    
    def _parse_gz(self, file_path: str) -> pd.DataFrame:
        """解析 GZ 文件"""
        try:
            with gzip.open(file_path, 'rt', encoding='utf-8') as f:
                # 根据原始文件名判断格式
                original_name = Path(file_path).stem
                ext = Path(original_name).suffix.lower().lstrip('.')
                
                if ext == 'csv':
                    return pd.read_csv(f)
                elif ext == 'json':
                    data = json.load(f)
                    return pd.DataFrame(data if isinstance(data, list) else [data])
                else:
                    # 尝试作为 CSV 解析
                    return pd.read_csv(f)
        except Exception as e:
            raise ValueError(f"GZ 解析错误: {str(e)}")
    
    def infer_data_types(self, df: pd.DataFrame) -> Dict[str, DataType]:
        """推断数据类型"""
        type_mapping = {}
        
        for column in df.columns:
            dtype = df[column].dtype
            
            if pd.api.types.is_integer_dtype(dtype):
                type_mapping[column] = DataType.INTEGER
            elif pd.api.types.is_float_dtype(dtype):
                type_mapping[column] = DataType.FLOAT
            elif pd.api.types.is_bool_dtype(dtype):
                type_mapping[column] = DataType.BOOLEAN
            elif pd.api.types.is_datetime64_any_dtype(dtype):
                type_mapping[column] = DataType.DATETIME
            elif pd.api.types.is_object_dtype(dtype):
                # 尝试转换为数值类型
                try:
                    pd.to_numeric(df[column].dropna())
                    type_mapping[column] = DataType.FLOAT
                except:
                    type_mapping[column] = DataType.STRING
            else:
                type_mapping[column] = DataType.OBJECT
        
        return type_mapping
    
    def generate_schema(self, df: pd.DataFrame, file_size: int) -> DataSchema:
        """生成数据模式"""
        type_mapping = self.infer_data_types(df)
        columns = []
        
        for column in df.columns:
            col_data = df[column]
            sample_values = col_data.dropna().head(5).tolist()
            
            column_info = ColumnInfo(
                name=column,
                data_type=type_mapping[column],
                null_count=int(col_data.isnull().sum()),
                unique_count=int(col_data.nunique()),
                sample_values=sample_values
            )
            columns.append(column_info)
        
        return DataSchema(
            columns=columns,
            row_count=len(df),
            file_size=file_size
        )
