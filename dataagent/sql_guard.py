"""
SQL 安全检查模块
防止 SQL 注入攻击和危险操作
"""
import re
import sqlparse
from typing import List, Set, Tuple
from sqlparse import sql, tokens


class SQLGuard:
    """SQL 安全守护"""
    
    def __init__(self):
        # 危险的 SQL 关键词
        self.dangerous_keywords = {
            'DROP', 'DELETE', 'UPDATE', 'INSERT', 'CREATE', 'ALTER', 
            'TRUNCATE', 'REPLACE', 'MERGE', 'EXEC', 'EXECUTE', 
            'CALL', 'DECLARE', 'SET', 'USE', 'SHOW', 'DESCRIBE',
            'EXPLAIN', 'GRANT', 'REVOKE', 'COMMIT', 'ROLLBACK',
            'SAVEPOINT', 'LOCK', 'UNLOCK'
        }
        
        # 允许的 SQL 关键词（只读操作）
        self.allowed_keywords = {
            'SELECT', 'FROM', 'WHERE', 'GROUP', 'BY', 'HAVING',
            'ORDER', 'LIMIT', 'OFFSET', 'AS', 'DISTINCT', 'UNION',
            'INTERSECT', 'EXCEPT', 'WITH', 'CASE', 'WHEN', 'THEN',
            'ELSE', 'END', 'AND', 'OR', 'NOT', 'IN', 'EXISTS',
            'BETWEEN', 'LIKE', 'IS', 'NULL', 'TRUE', 'FALSE',
            'COUNT', 'SUM', 'AVG', 'MIN', 'MAX', 'ROUND', 'ABS',
            'UPPER', 'LOWER', 'LENGTH', 'SUBSTR', 'TRIM', 'CAST',
            'COALESCE', 'NULLIF', 'ISNULL', 'IFNULL'
        }
        
        # 危险的函数和操作
        self.dangerous_functions = {
            'LOAD_FILE', 'INTO OUTFILE', 'INTO DUMPFILE', 'LOAD DATA',
            'SYSTEM', 'SHELL', 'EVAL', 'EXEC', 'EXECUTE', 'SP_',
            'XP_', 'OPENROWSET', 'OPENDATASOURCE', 'BULK'
        }
        
        # 危险的字符模式
        self.dangerous_patterns = [
            r'--',  # SQL 注释
            r'/\*.*?\*/',  # 多行注释
            r';\s*$',  # 语句结尾的分号
            r';\s*\w+',  # 分号后跟其他语句
            r'@@\w+',  # 系统变量
            r'INFORMATION_SCHEMA',  # 信息模式
            r'MYSQL\.',  # MySQL 系统数据库
            r'SYS\.',  # 系统数据库
            r'PERFORMANCE_SCHEMA',  # 性能模式
            r'pg_\w+',  # PostgreSQL 系统表
            r'sqlite_\w+',  # SQLite 系统表
        ]
    
    def validate_sql(self, sql_query: str) -> Tuple[bool, str]:
        """
        验证 SQL 查询的安全性
        返回: (是否安全, 错误信息)
        """
        if not sql_query or not sql_query.strip():
            return False, "SQL 查询不能为空"
        
        # 基本长度检查
        if len(sql_query) > 10000:
            return False, "SQL 查询过长，可能存在安全风险"
        
        # 检查危险模式
        for pattern in self.dangerous_patterns:
            if re.search(pattern, sql_query, re.IGNORECASE):
                return False, f"检测到危险模式: {pattern}"
        
        # 解析 SQL
        try:
            parsed = sqlparse.parse(sql_query)
        except Exception as e:
            return False, f"SQL 解析错误: {str(e)}"
        
        if not parsed:
            return False, "无法解析 SQL 查询"
        
        # 检查每个语句
        for statement in parsed:
            is_safe, error = self._validate_statement(statement)
            if not is_safe:
                return False, error
        
        return True, "SQL 查询安全"
    
    def _validate_statement(self, statement: sql.Statement) -> Tuple[bool, str]:
        """验证单个 SQL 语句"""
        # 简化检查：直接检查 SQL 文本
        sql_text = str(statement).strip().upper()

        # 必须以 SELECT 开头
        if not sql_text.startswith('SELECT'):
            return False, f"只允许 SELECT 查询"

        # 检查危险关键词
        for keyword in self.dangerous_keywords:
            if keyword in sql_text:
                return False, f"不允许的 SQL 操作: {keyword}"
        
        # 检查危险函数
        sql_text = str(statement).upper()
        for func in self.dangerous_functions:
            if func in sql_text:
                return False, f"不允许的函数: {func}"
        
        # 检查嵌套查询深度
        nested_depth = self._count_nested_queries(statement)
        if nested_depth > 3:
            return False, f"嵌套查询深度过深: {nested_depth}"
        
        # 检查表名（只允许访问 'data' 表）
        table_names = self._extract_table_names(statement)
        for table_name in table_names:
            if table_name.upper() != 'DATA':
                return False, f"只允许访问 'data' 表，检测到: {table_name}"
        
        return True, "语句安全"
    
    def _count_nested_queries(self, statement: sql.Statement) -> int:
        """计算嵌套查询深度"""
        depth = 0
        max_depth = 0
        
        for token in statement.flatten():
            if token.ttype is tokens.Punctuation:
                if token.value == '(':
                    depth += 1
                    max_depth = max(max_depth, depth)
                elif token.value == ')':
                    depth -= 1
        
        return max_depth
    
    def _extract_table_names(self, statement: sql.Statement) -> Set[str]:
        """提取表名"""
        table_names = set()

        # 简单的表名提取逻辑
        tokens_list = list(statement.flatten())
        from_found = False

        for i, token in enumerate(tokens_list):
            if token.ttype is tokens.Keyword and token.value.upper() == 'FROM':
                from_found = True
                continue

            if from_found and token.ttype is tokens.Name:
                # 只添加紧跟在 FROM 后面的第一个名称作为表名
                table_names.add(token.value)
                from_found = False  # 重置，处理下一个 FROM
            elif from_found and token.ttype is tokens.Keyword:
                # 如果遇到其他关键词，重置 from_found
                from_found = False

        return table_names
    
    def sanitize_sql(self, sql_query: str) -> str:
        """清理 SQL 查询"""
        # 移除注释
        sql_query = re.sub(r'--.*$', '', sql_query, flags=re.MULTILINE)
        sql_query = re.sub(r'/\*.*?\*/', '', sql_query, flags=re.DOTALL)
        
        # 移除多余的空白字符
        sql_query = re.sub(r'\s+', ' ', sql_query).strip()
        
        # 移除结尾的分号
        sql_query = re.sub(r';\s*$', '', sql_query)
        
        return sql_query
    
    def get_allowed_operations(self) -> List[str]:
        """获取允许的操作列表"""
        return [
            "SELECT - 查询数据",
            "WHERE - 条件过滤",
            "GROUP BY - 分组",
            "HAVING - 分组条件",
            "ORDER BY - 排序",
            "LIMIT - 限制结果数量",
            "聚合函数 - COUNT, SUM, AVG, MIN, MAX",
            "字符串函数 - UPPER, LOWER, LENGTH, SUBSTR",
            "数学函数 - ROUND, ABS",
            "条件函数 - CASE WHEN, COALESCE, NULLIF"
        ]
    
    def get_security_tips(self) -> List[str]:
        """获取安全提示"""
        return [
            "只允许 SELECT 查询操作",
            "不允许修改、删除或创建数据",
            "不允许访问系统表或元数据",
            "不允许执行存储过程或函数",
            "查询复杂度有限制",
            "只能访问上传的数据表 'data'"
        ]
