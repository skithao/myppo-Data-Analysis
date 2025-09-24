#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
专业数据分析工具包 - 学生数据集分析系统
Author: sunsky
Created: 2025-09-25
TODO: 适配更多数据集类型，增加机器学习预测功能

功能说明：
- 自动读取并分析指定数据集内容
- 计算关键统计指标：均值、中位数、标准差、四分位数、极值
- 生成IEEE标准专业图表：箱线图、直方图、散点图、热图等
- 完整分析过程日志记录
"""

import os
import sys
import logging
import warnings
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any
import json

# 忽略警告信息
warnings.filterwarnings('ignore')

# 统计分析库
from scipy import stats
from scipy.stats import normaltest, shapiro
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

# 配置matplotlib支持中文
import matplotlib.font_manager as fm

# 验证字体可用性
def verify_font_availability():
    """验证中文字体是否可用"""
    available_fonts = [f.name for f in fm.fontManager.ttflist]
    chinese_fonts = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
    
    print("=== 字体配置验证 ===")
    for font in chinese_fonts:
        if font in available_fonts:
            print(f"✓ {font} - 可用")
        else:
            print(f"✗ {font} - 不可用")

# 执行字体验证
verify_font_availability()

# 首先设置中文字体（在scienceplots之前）
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 10
plt.rcParams['font.family'] = 'sans-serif'

# 科学绘图库（在字体设置之后加载）
try:
    import scienceplots
    # 使用不需要LaTeX的样式，但保持中文字体设置
    plt.style.use(['science', 'no-latex'])
    # 重新确保中文字体设置（scienceplots可能会覆盖）
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    plt.rcParams['font.size'] = 10
    plt.rcParams['font.family'] = 'sans-serif'
    print("✓ SciencePlots已加载，中文字体设置已保护")
except ImportError:
    warnings.warn("SciencePlots未安装，将使用默认样式")
    print("✓ 使用默认样式，中文字体正常")

# IEEE标准配色方案
COLORS = {
    'deep_blue': '#2878B5',      # RGB(40,120,181)
    'light_blue': '#9AC9DB',     # RGB(154,201,219)
    'light_orange': '#F8AC8C',   # RGB(248,172,140)
    'red': '#C82423',            # RGB(200,36,35)
    'light_red': '#FF8884'       # RGB(255,136,132)
}

# 图表尺寸配置（IEEE标准）
FIGURE_SIZES = {
    'single_column': (8/2.54, 6/2.54),    # 8cm转换为英寸
    'double_column': (16/2.54, 12/2.54),  # 16cm转换为英寸
    'square': (8/2.54, 8/2.54)
}

class DataAnalysisToolkit:
    """
    专业数据分析工具包
    
    主要功能：
    1. 数据加载与预处理
    2. 统计指标计算
    3. 专业可视化图表生成
    4. 分析结果输出与日志记录
    """
    
    def __init__(self, data_dir: str, log_level: str = 'INFO'):
        """
        初始化数据分析工具包
        
        Args:
            data_dir: 数据目录路径
            log_level: 日志级别
        """
        self.data_dir = Path(data_dir)
        self.results_dir = None
        self.logger = self._setup_logger(log_level)
        self.datasets = {}
        self.analysis_results = {}
        
        # 创建分析结果存储目录
        self._create_output_directories()
        
    def _setup_logger(self, log_level: str) -> logging.Logger:
        """设置日志系统"""
        logger = logging.getLogger('DataAnalysisToolkit')
        logger.setLevel(getattr(logging, log_level.upper()))
        
        # 创建日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        return logger
        
    def _create_output_directories(self):
        """创建输出目录结构"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.results_dir = self.data_dir / f"analysis_results_{timestamp}"
        self.results_dir.mkdir(exist_ok=True)
        
        # 创建子目录
        (self.results_dir / "figures").mkdir(exist_ok=True)
        (self.results_dir / "statistics").mkdir(exist_ok=True)
        (self.results_dir / "logs").mkdir(exist_ok=True)
        
        # 设置文件日志处理器
        file_handler = logging.FileHandler(
            self.results_dir / "logs" / f"analysis_{timestamp}.log",
            encoding='utf-8'
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
        self.logger.addHandler(file_handler)
        
    def load_datasets(self) -> Dict[str, pd.DataFrame]:
        """
        自动加载数据目录下的所有CSV数据集
        
        Returns:
            包含所有数据集的字典
        """
        self.logger.info("开始加载数据集...")
        
        # 查找所有CSV文件
        csv_files = list(self.data_dir.glob("**/*_sample.csv"))
        
        for csv_file in csv_files:
            dataset_name = csv_file.parent.name
            try:
                df = pd.read_csv(csv_file)
                self.datasets[dataset_name] = df
                self.logger.info(f"成功加载数据集: {dataset_name}, 形状: {df.shape}")
                
                # 创建数据集专用分析目录
                dataset_analysis_dir = csv_file.parent / "analysis"
                dataset_analysis_dir.mkdir(exist_ok=True)
                
            except Exception as e:
                self.logger.error(f"加载数据集 {dataset_name} 失败: {str(e)}")
                
        self.logger.info(f"总共加载了 {len(self.datasets)} 个数据集")
        return self.datasets
        
    def calculate_statistics(self, df: pd.DataFrame, dataset_name: str) -> Dict[str, Any]:
        """
        计算数据集的关键统计指标
        
        Args:
            df: 数据框
            dataset_name: 数据集名称
            
        Returns:
            统计指标字典
        """
        self.logger.info(f"计算数据集 {dataset_name} 的统计指标...")
        
        stats_dict = {
            'dataset_name': dataset_name,
            'shape': df.shape,
            'columns': list(df.columns),
            'numeric_columns': [],
            'categorical_columns': [],
            'missing_values': {},
            'statistics': {}
        }
        
        # 识别数值型和分类型列
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        stats_dict['numeric_columns'] = numeric_cols
        stats_dict['categorical_columns'] = categorical_cols
        
        # 缺失值统计
        for col in df.columns:
            missing_count = df[col].isnull().sum()
            if missing_count > 0:
                stats_dict['missing_values'][col] = {
                    'count': int(missing_count),
                    'percentage': float(missing_count / len(df) * 100)
                }
        
        # 数值型列统计
        for col in numeric_cols:
            col_data = df[col].dropna()
            if len(col_data) > 0:
                stats_dict['statistics'][col] = {
                    'count': int(len(col_data)),
                    'mean': float(col_data.mean()),
                    'median': float(col_data.median()),
                    'std': float(col_data.std()),
                    'min': float(col_data.min()),
                    'max': float(col_data.max()),
                    'q25': float(col_data.quantile(0.25)),
                    'q75': float(col_data.quantile(0.75)),
                    'iqr': float(col_data.quantile(0.75) - col_data.quantile(0.25)),
                    'skewness': float(col_data.skew()),
                    'kurtosis': float(col_data.kurtosis())
                }
                
                # 异常值检测（IQR方法）
                q1, q3 = col_data.quantile([0.25, 0.75])
                iqr = q3 - q1
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr
                outliers = col_data[(col_data < lower_bound) | (col_data > upper_bound)]
                
                stats_dict['statistics'][col]['outliers'] = {
                    'count': int(len(outliers)),
                    'percentage': float(len(outliers) / len(col_data) * 100),
                    'values': outliers.tolist()[:10]  # 只保存前10个异常值
                }
                
                # 正态性检验
                if len(col_data) >= 8:  # Shapiro-Wilk检验最少需要8个样本
                    try:
                        shapiro_stat, shapiro_p = shapiro(col_data)
                        stats_dict['statistics'][col]['normality_test'] = {
                            'shapiro_stat': float(shapiro_stat),
                            'shapiro_p_value': float(shapiro_p),
                            'is_normal': bool(shapiro_p > 0.05)
                        }
                    except:
                        pass
        
        # 分类型列统计
        for col in categorical_cols:
            col_data = df[col].dropna()
            if len(col_data) > 0:
                value_counts = col_data.value_counts()
                stats_dict['statistics'][col] = {
                    'unique_count': int(col_data.nunique()),
                    'most_frequent': str(value_counts.index[0]),
                    'most_frequent_count': int(value_counts.iloc[0]),
                    'value_counts': value_counts.head(10).to_dict()
                }
        
        self.analysis_results[dataset_name] = stats_dict
        self.logger.info(f"完成数据集 {dataset_name} 统计指标计算")
        
        return stats_dict
        
    def save_statistics(self, stats_dict: Dict[str, Any], dataset_name: str):
        """保存统计结果到JSON文件"""
        output_file = self.results_dir / "statistics" / f"{dataset_name}_statistics.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(stats_dict, f, ensure_ascii=False, indent=2)
            
        self.logger.info(f"统计结果已保存到: {output_file}")
        
    def create_boxplot(self, df: pd.DataFrame, dataset_name: str, 
                      columns: List[str] = None, figsize: Tuple[float, float] = None):
        """
        创建专业箱线图，展示数据离散度并标注异常值
        
        Args:
            df: 数据框
            dataset_name: 数据集名称
            columns: 要绘制的列名列表
            figsize: 图像尺寸
        """
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
            
        if not columns:
            self.logger.warning(f"数据集 {dataset_name} 没有数值型列，跳过箱线图绘制")
            return
            
        if figsize is None:
            figsize = FIGURE_SIZES['double_column'] if len(columns) > 3 else FIGURE_SIZES['single_column']
            
        fig, ax = plt.subplots(figsize=figsize, dpi=300)
        
        # 创建箱线图
        box_plot = ax.boxplot([df[col].dropna() for col in columns], 
                             labels=columns, patch_artist=True)
        
        # 设置颜色
        colors = [COLORS['deep_blue'], COLORS['light_blue'], COLORS['light_orange'], 
                 COLORS['red'], COLORS['light_red']]
        for patch, color in zip(box_plot['boxes'], colors * len(columns)):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
            
        # 设置样式
        ax.set_title(f'{dataset_name} - 数据分布箱线图', fontsize=12, fontweight='bold')
        ax.set_ylabel('数值', fontsize=10)
        ax.grid(True, alpha=0.3, linestyle='--')
        
        # 旋转x轴标签以避免重叠
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        # 保存图像
        output_file = self.results_dir / "figures" / f"{dataset_name}_boxplot.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.logger.info(f"箱线图已保存: {output_file}")
        
    def create_histogram(self, df: pd.DataFrame, dataset_name: str, 
                        columns: List[str] = None):
        """
        创建直方图，检验数据正态分布特性，包含正态曲线对比
        """
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
            
        if not columns:
            return
            
        n_cols = min(3, len(columns))
        n_rows = (len(columns) + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=FIGURE_SIZES['double_column'], dpi=300)
        if n_rows == 1 and n_cols == 1:
            axes = [axes]
        elif n_rows == 1:
            axes = axes
        else:
            axes = axes.flatten()
            
        for i, col in enumerate(columns):
            if i >= len(axes):
                break
                
            ax = axes[i]
            data = df[col].dropna()
            
            # 绘制直方图
            n, bins, patches = ax.hist(data, bins=30, density=True, alpha=0.7, 
                                     color=COLORS['light_blue'], edgecolor='black', linewidth=0.5)
            
            # 添加正态分布曲线
            mu, sigma = data.mean(), data.std()
            x = np.linspace(data.min(), data.max(), 100)
            normal_curve = stats.norm.pdf(x, mu, sigma)
            ax.plot(x, normal_curve, color=COLORS['red'], linewidth=2, 
                   label=f'正态分布 (μ={mu:.2f}, σ={sigma:.2f})')
            
            ax.set_title(f'{col} 分布', fontsize=10)
            ax.set_xlabel('数值', fontsize=9)
            ax.set_ylabel('密度', fontsize=9)
            ax.legend(fontsize=8)
            ax.grid(True, alpha=0.3)
            
        # 隐藏多余的子图
        for i in range(len(columns), len(axes)):
            axes[i].set_visible(False)
            
        plt.suptitle(f'{dataset_name} - 数据分布直方图', fontsize=12, fontweight='bold')
        plt.tight_layout()
        
        output_file = self.results_dir / "figures" / f"{dataset_name}_histogram.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.logger.info(f"直方图已保存: {output_file}")
        
    def create_correlation_heatmap(self, df: pd.DataFrame, dataset_name: str):
        """
        创建相关系数矩阵热图，显示显著性标记
        """
        numeric_df = df.select_dtypes(include=[np.number])
        if numeric_df.shape[1] < 2:
            self.logger.warning(f"数据集 {dataset_name} 数值列少于2个，跳过相关性热图")
            return
            
        # 计算相关系数矩阵
        corr_matrix = numeric_df.corr()
        
        # 计算p值矩阵
        n = len(numeric_df)
        p_values = np.zeros_like(corr_matrix)
        for i in range(len(corr_matrix.columns)):
            for j in range(len(corr_matrix.columns)):
                if i != j:
                    _, p_val = stats.pearsonr(numeric_df.iloc[:, i], numeric_df.iloc[:, j])
                    p_values[i, j] = p_val
                    
        # 创建显著性标记
        significance_mask = p_values < 0.05
        
        fig, ax = plt.subplots(figsize=FIGURE_SIZES['square'], dpi=300)
        
        # 绘制热图
        sns.heatmap(corr_matrix, annot=True, cmap='RdBu_r', center=0,
                   square=True, ax=ax, cbar_kws={'shrink': 0.8},
                   fmt='.2f', annot_kws={'size': 8})
        
        # 添加显著性标记
        for i in range(len(corr_matrix.columns)):
            for j in range(len(corr_matrix.columns)):
                if significance_mask[i, j] and i != j:
                    ax.text(j + 0.5, i + 0.7, '*', ha='center', va='center',
                           color='white', fontsize=12, fontweight='bold')
        
        ax.set_title(f'{dataset_name} - 相关系数矩阵\n(*表示p<0.05)', 
                    fontsize=12, fontweight='bold')
        
        plt.tight_layout()
        
        output_file = self.results_dir / "figures" / f"{dataset_name}_correlation_heatmap.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.logger.info(f"相关性热图已保存: {output_file}")
        
    def create_scatter_plot(self, df: pd.DataFrame, dataset_name: str, 
                           x_col: str = None, y_col: str = None):
        """
        创建散点图，添加趋势线和置信区间
        """
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if len(numeric_cols) < 2:
            return
            
        if x_col is None or y_col is None:
            # 选择相关性最高的两列
            corr_matrix = df[numeric_cols].corr()
            # 找到非对角线上绝对值最大的相关系数
            mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
            corr_values = corr_matrix.where(mask)
            max_corr_idx = np.unravel_index(np.nanargmax(np.abs(corr_values)), corr_values.shape)
            x_col, y_col = corr_matrix.columns[max_corr_idx[1]], corr_matrix.columns[max_corr_idx[0]]
            
        fig, ax = plt.subplots(figsize=FIGURE_SIZES['single_column'], dpi=300)
        
        # 绘制散点图
        ax.scatter(df[x_col], df[y_col], alpha=0.6, color=COLORS['deep_blue'], s=30)
        
        # 添加趋势线和置信区间
        sns.regplot(x=x_col, y=y_col, data=df, ax=ax, scatter=False,
                   color=COLORS['red'], line_kws={'linewidth': 2})
        
        # 计算相关系数
        corr_coef, p_value = stats.pearsonr(df[x_col].dropna(), df[y_col].dropna())
        
        ax.set_title(f'{dataset_name} - {x_col} vs {y_col}\nr={corr_coef:.3f}, p={p_value:.3f}', 
                    fontsize=10, fontweight='bold')
        ax.set_xlabel(x_col, fontsize=9)
        ax.set_ylabel(y_col, fontsize=9)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        output_file = self.results_dir / "figures" / f"{dataset_name}_scatter_{x_col}_vs_{y_col}.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.logger.info(f"散点图已保存: {output_file}")
        
    def analyze_dataset(self, dataset_name: str) -> Dict[str, Any]:
        """
        对单个数据集进行完整分析
        
        Args:
            dataset_name: 数据集名称
            
        Returns:
            分析结果字典
        """
        if dataset_name not in self.datasets:
            self.logger.error(f"数据集 {dataset_name} 不存在")
            return {}
            
        df = self.datasets[dataset_name]
        self.logger.info(f"开始分析数据集: {dataset_name}")
        
        # 计算统计指标
        stats_result = self.calculate_statistics(df, dataset_name)
        
        # 保存统计结果
        self.save_statistics(stats_result, dataset_name)
        
        # 生成可视化图表
        self.create_boxplot(df, dataset_name)
        self.create_histogram(df, dataset_name)
        self.create_correlation_heatmap(df, dataset_name)
        self.create_scatter_plot(df, dataset_name)
        
        self.logger.info(f"完成数据集 {dataset_name} 的分析")
        
        return stats_result
        
    def analyze_all_datasets(self) -> Dict[str, Dict[str, Any]]:
        """
        分析所有加载的数据集
        
        Returns:
            所有数据集的分析结果
        """
        self.logger.info("开始分析所有数据集...")
        
        all_results = {}
        for dataset_name in self.datasets.keys():
            try:
                result = self.analyze_dataset(dataset_name)
                all_results[dataset_name] = result
            except Exception as e:
                self.logger.error(f"分析数据集 {dataset_name} 时出错: {str(e)}")
                
        # 生成汇总报告
        self._generate_summary_report(all_results)
        
        self.logger.info("所有数据集分析完成")
        return all_results
        
    def _generate_summary_report(self, all_results: Dict[str, Dict[str, Any]]):
        """生成汇总分析报告"""
        report_file = self.results_dir / "analysis_summary_report.md"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("# 数据分析汇总报告\n\n")
            f.write(f"**分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**分析数据集数量**: {len(all_results)}\n\n")
            
            for dataset_name, result in all_results.items():
                f.write(f"## {dataset_name}\n\n")
                f.write(f"- **数据形状**: {result['shape']}\n")
                f.write(f"- **数值型列**: {len(result['numeric_columns'])}\n")
                f.write(f"- **分类型列**: {len(result['categorical_columns'])}\n")
                
                if result['missing_values']:
                    f.write(f"- **缺失值**: {len(result['missing_values'])} 列存在缺失值\n")
                else:
                    f.write("- **缺失值**: 无缺失值\n")
                    
                f.write("\n### 主要统计指标\n\n")
                for col, stats in result['statistics'].items():
                    if isinstance(stats, dict) and 'mean' in stats:
                        f.write(f"**{col}**:\n")
                        f.write(f"- 均值: {stats['mean']:.2f}\n")
                        f.write(f"- 标准差: {stats['std']:.2f}\n")
                        f.write(f"- 异常值: {stats['outliers']['count']} 个 ({stats['outliers']['percentage']:.1f}%)\n\n")
                        
                f.write("\n---\n\n")
                
        self.logger.info(f"汇总报告已保存: {report_file}")


def main():
    """主程序入口"""
    # 设置数据目录
    data_dir = Path(__file__).parent
    
    # 创建分析工具实例
    analyzer = DataAnalysisToolkit(data_dir, log_level='INFO')
    
    # 加载数据集
    datasets = analyzer.load_datasets()
    
    if not datasets:
        print("未找到数据集文件，请检查数据目录")
        return
        
    # 分析所有数据集
    results = analyzer.analyze_all_datasets()
    
    print(f"\n分析完成！结果保存在: {analyzer.results_dir}")
    print(f"共分析了 {len(results)} 个数据集")


if __name__ == "__main__":
    main()