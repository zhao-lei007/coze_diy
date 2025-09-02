"""
图表生成模块
生成 data URI 格式的图表
"""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.offline import plot
import io
import base64
from typing import Optional, Dict, Any, List
from models import ChartConfig
import numpy as np


class ChartGenerator:
    """图表生成器"""
    
    def __init__(self):
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 设置样式
        sns.set_style("whitegrid")
        plt.style.use('seaborn-v0_8')
    
    def generate_chart(self, df: pd.DataFrame, config: ChartConfig) -> str:
        """生成图表并返回 data URI"""
        chart_type = config.chart_type.lower()
        
        if chart_type == 'bar':
            return self._generate_bar_chart(df, config)
        elif chart_type == 'line':
            return self._generate_line_chart(df, config)
        elif chart_type == 'scatter':
            return self._generate_scatter_chart(df, config)
        elif chart_type == 'histogram':
            return self._generate_histogram(df, config)
        elif chart_type == 'box':
            return self._generate_box_plot(df, config)
        elif chart_type == 'pie':
            return self._generate_pie_chart(df, config)
        elif chart_type == 'heatmap':
            return self._generate_heatmap(df, config)
        elif chart_type == 'violin':
            return self._generate_violin_plot(df, config)
        else:
            raise ValueError(f"不支持的图表类型: {chart_type}")
    
    def _generate_bar_chart(self, df: pd.DataFrame, config: ChartConfig) -> str:
        """生成柱状图"""
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        if config.x_column and config.y_column:
            # 分组柱状图
            df_grouped = df.groupby(config.x_column)[config.y_column].sum().reset_index()
            ax.bar(df_grouped[config.x_column], df_grouped[config.y_column])
            ax.set_xlabel(config.x_column)
            ax.set_ylabel(config.y_column)
        elif config.x_column:
            # 计数柱状图
            value_counts = df[config.x_column].value_counts()
            ax.bar(value_counts.index, value_counts.values)
            ax.set_xlabel(config.x_column)
            ax.set_ylabel('计数')
        
        if config.title:
            ax.set_title(config.title)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        return self._fig_to_data_uri(fig)
    
    def _generate_line_chart(self, df: pd.DataFrame, config: ChartConfig) -> str:
        """生成折线图"""
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        if config.x_column and config.y_column:
            df_sorted = df.sort_values(config.x_column)
            ax.plot(df_sorted[config.x_column], df_sorted[config.y_column], marker='o')
            ax.set_xlabel(config.x_column)
            ax.set_ylabel(config.y_column)
        
        if config.title:
            ax.set_title(config.title)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        return self._fig_to_data_uri(fig)
    
    def _generate_scatter_chart(self, df: pd.DataFrame, config: ChartConfig) -> str:
        """生成散点图"""
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        if config.x_column and config.y_column:
            ax.scatter(df[config.x_column], df[config.y_column], alpha=0.6)
            ax.set_xlabel(config.x_column)
            ax.set_ylabel(config.y_column)
        
        if config.title:
            ax.set_title(config.title)
        
        plt.tight_layout()
        
        return self._fig_to_data_uri(fig)
    
    def _generate_histogram(self, df: pd.DataFrame, config: ChartConfig) -> str:
        """生成直方图"""
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        if config.x_column:
            ax.hist(df[config.x_column].dropna(), bins=30, alpha=0.7, edgecolor='black')
            ax.set_xlabel(config.x_column)
            ax.set_ylabel('频次')
        
        if config.title:
            ax.set_title(config.title)
        
        plt.tight_layout()
        
        return self._fig_to_data_uri(fig)
    
    def _generate_box_plot(self, df: pd.DataFrame, config: ChartConfig) -> str:
        """生成箱线图"""
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        if config.x_column and config.y_column:
            # 分组箱线图
            df.boxplot(column=config.y_column, by=config.x_column, ax=ax)
        elif config.y_column:
            # 单变量箱线图
            ax.boxplot(df[config.y_column].dropna())
            ax.set_ylabel(config.y_column)
        
        if config.title:
            ax.set_title(config.title)
        
        plt.tight_layout()
        
        return self._fig_to_data_uri(fig)
    
    def _generate_pie_chart(self, df: pd.DataFrame, config: ChartConfig) -> str:
        """生成饼图"""
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        if config.x_column:
            value_counts = df[config.x_column].value_counts()
            ax.pie(value_counts.values, labels=value_counts.index, autopct='%1.1f%%')
        
        if config.title:
            ax.set_title(config.title)
        
        plt.tight_layout()
        
        return self._fig_to_data_uri(fig)
    
    def _generate_heatmap(self, df: pd.DataFrame, config: ChartConfig) -> str:
        """生成热力图"""
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        # 只选择数值列
        numeric_df = df.select_dtypes(include=[np.number])
        if not numeric_df.empty:
            correlation_matrix = numeric_df.corr()
            sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0, ax=ax)
        
        if config.title:
            ax.set_title(config.title)
        
        plt.tight_layout()
        
        return self._fig_to_data_uri(fig)
    
    def _generate_violin_plot(self, df: pd.DataFrame, config: ChartConfig) -> str:
        """生成小提琴图"""
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        if config.x_column and config.y_column:
            sns.violinplot(data=df, x=config.x_column, y=config.y_column, ax=ax)
        elif config.y_column:
            sns.violinplot(y=df[config.y_column], ax=ax)
        
        if config.title:
            ax.set_title(config.title)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        return self._fig_to_data_uri(fig)
    
    def _fig_to_data_uri(self, fig) -> str:
        """将 matplotlib 图表转换为 data URI"""
        buffer = io.BytesIO()
        fig.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
        buffer.seek(0)
        
        # 编码为 base64
        image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        plt.close(fig)  # 关闭图表释放内存
        
        return f"data:image/png;base64,{image_base64}"
    
    def generate_plotly_chart(self, df: pd.DataFrame, config: ChartConfig) -> str:
        """使用 Plotly 生成交互式图表"""
        chart_type = config.chart_type.lower()
        
        if chart_type == 'bar':
            fig = px.bar(df, x=config.x_column, y=config.y_column, title=config.title)
        elif chart_type == 'line':
            fig = px.line(df, x=config.x_column, y=config.y_column, title=config.title)
        elif chart_type == 'scatter':
            fig = px.scatter(df, x=config.x_column, y=config.y_column, title=config.title)
        elif chart_type == 'histogram':
            fig = px.histogram(df, x=config.x_column, title=config.title)
        elif chart_type == 'box':
            fig = px.box(df, x=config.x_column, y=config.y_column, title=config.title)
        else:
            raise ValueError(f"Plotly 不支持的图表类型: {chart_type}")
        
        # 设置图表大小
        fig.update_layout(width=config.width, height=config.height)
        
        # 转换为 HTML 并提取图表部分
        html_str = plot(fig, output_type='div', include_plotlyjs=True)
        
        # 转换为 data URI
        html_base64 = base64.b64encode(html_str.encode('utf-8')).decode('utf-8')
        return f"data:text/html;base64,{html_base64}"
    
    def auto_suggest_charts(self, df: pd.DataFrame) -> List[ChartConfig]:
        """自动推荐适合的图表类型"""
        suggestions = []
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        # 单变量分析
        for col in numeric_cols:
            suggestions.append(ChartConfig(
                chart_type="histogram",
                x_column=col,
                title=f"{col} 分布图"
            ))
        
        for col in categorical_cols:
            if df[col].nunique() <= 10:  # 类别不太多时推荐饼图
                suggestions.append(ChartConfig(
                    chart_type="pie",
                    x_column=col,
                    title=f"{col} 分布图"
                ))
        
        # 双变量分析
        if len(numeric_cols) >= 2:
            suggestions.append(ChartConfig(
                chart_type="scatter",
                x_column=numeric_cols[0],
                y_column=numeric_cols[1],
                title=f"{numeric_cols[0]} vs {numeric_cols[1]}"
            ))
        
        if len(categorical_cols) >= 1 and len(numeric_cols) >= 1:
            suggestions.append(ChartConfig(
                chart_type="box",
                x_column=categorical_cols[0],
                y_column=numeric_cols[0],
                title=f"{categorical_cols[0]} 分组的 {numeric_cols[0]} 分布"
            ))
        
        # 相关性热力图
        if len(numeric_cols) >= 3:
            suggestions.append(ChartConfig(
                chart_type="heatmap",
                title="数值变量相关性热力图"
            ))
        
        return suggestions[:5]  # 最多返回5个建议
