#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高级可视化模块 - 专业学术图表生成
Author: sunsky
Created: 2025-09-25
TODO: 增加3D可视化功能，支持交互式图表

功能说明：
- 火山图：标注显著差异点（p<0.05）
- 小提琴图：对比多组均值和分布特征
- 多面板图：支持按指定维度自动分面
- 分组条形图：多维度数据对比
- 专业学术排版：IEEE标准配色和尺寸
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import ttest_ind, mannwhitneyu
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from typing import Dict, List, Tuple, Optional, Any
import warnings
from pathlib import Path

# 忽略警告信息
warnings.filterwarnings('ignore')

# 配置matplotlib支持中文
import matplotlib.font_manager as fm

# 验证字体可用性
def verify_font_availability():
    """验证中文字体是否可用"""
    available_fonts = [f.name for f in fm.fontManager.ttflist]
    chinese_fonts = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
    
    print("=== Advanced Visualizations 字体配置验证 ===")
    for font in chinese_fonts:
        if font in available_fonts:
            print(f"✓ {font} - 可用")
        else:
            print(f"✗ {font} - 不可用")

# 执行字体验证
verify_font_availability()

# 首先设置中文字体（确保优先级）
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 10
plt.rcParams['font.family'] = 'sans-serif'

# 科学绘图库（如果需要）
try:
    import scienceplots
    # 使用不需要LaTeX的样式，但保持中文字体设置
    plt.style.use(['science', 'no-latex'])
    # 重新确保中文字体设置（scienceplots可能会覆盖）
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    plt.rcParams['font.size'] = 10
    plt.rcParams['font.family'] = 'sans-serif'
    print("✓ Advanced Visualizations SciencePlots已加载，中文字体设置已保护")
except ImportError:
    print("✓ Advanced Visualizations 使用默认样式，中文字体正常")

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
    'square': (8/2.54, 8/2.54),
    'wide': (16/2.54, 8/2.54)
}

class AdvancedVisualizations:
    """
    高级可视化图表生成器
    
    专业功能：
    1. 火山图 - 显著性差异分析
    2. 小提琴图 - 分布形状对比
    3. 多面板图 - 分面数据展示
    4. 分组条形图 - 多维度对比
    5. PCA降维可视化
    """
    
    def __init__(self, output_dir: Path):
        """
        初始化高级可视化器
        
        Args:
            output_dir: 输出目录路径
        """
        self.output_dir = output_dir
        self.figures_dir = output_dir / "figures"
        self.figures_dir.mkdir(exist_ok=True)
        
    def create_volcano_plot(self, df: pd.DataFrame, dataset_name: str, 
                           group_col: str = None, value_cols: List[str] = None,
                           alpha: float = 0.05, fold_change_threshold: float = 1.5):
        """
        创建火山图，标注显著差异点（p<0.05）
        
        Args:
            df: 数据框
            dataset_name: 数据集名称
            group_col: 分组列名
            value_cols: 数值列名列表
            alpha: 显著性水平
            fold_change_threshold: 倍数变化阈值
        """
        # 自动选择分组列（分类型列）
        if group_col is None:
            categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
            if not categorical_cols:
                print(f"数据集 {dataset_name} 没有分类列，无法创建火山图")
                return
            group_col = categorical_cols[0]
            
        # 自动选择数值列
        if value_cols is None:
            value_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            
        if len(df[group_col].unique()) != 2:
            print(f"分组列 {group_col} 不是二分类，无法创建火山图")
            return
            
        groups = df[group_col].unique()
        group1_data = df[df[group_col] == groups[0]]
        group2_data = df[df[group_col] == groups[1]]
        
        # 计算每个变量的统计量
        results = []
        for col in value_cols:
            if col == group_col:
                continue
                
            data1 = group1_data[col].dropna()
            data2 = group2_data[col].dropna()
            
            if len(data1) < 3 or len(data2) < 3:
                continue
                
            # 计算均值差异和倍数变化
            mean1, mean2 = data1.mean(), data2.mean()
            fold_change = mean2 / mean1 if mean1 != 0 else 1
            log2_fold_change = np.log2(abs(fold_change)) if fold_change != 0 else 0
            
            # 进行t检验
            try:
                t_stat, p_value = ttest_ind(data1, data2)
                log10_p = -np.log10(p_value) if p_value > 0 else 10
            except:
                continue
                
            results.append({
                'variable': col,
                'log2_fold_change': log2_fold_change,
                'log10_p_value': log10_p,
                'p_value': p_value,
                'mean1': mean1,
                'mean2': mean2,
                'significant': p_value < alpha and abs(log2_fold_change) > np.log2(fold_change_threshold)
            })
            
        if not results:
            print(f"数据集 {dataset_name} 没有足够的数据进行火山图分析")
            return
            
        results_df = pd.DataFrame(results)
        
        # 创建火山图
        fig, ax = plt.subplots(figsize=FIGURE_SIZES['single_column'], dpi=300)
        
        # 绘制所有点
        scatter = ax.scatter(results_df['log2_fold_change'], results_df['log10_p_value'],
                            c=results_df['significant'].map({True: COLORS['red'], False: COLORS['light_blue']}),
                            alpha=0.7, s=50)
        
        # 添加显著性阈值线
        ax.axhline(y=-np.log10(alpha), color=COLORS['deep_blue'], linestyle='--', alpha=0.7, 
                  label=f'p = {alpha}')
        ax.axvline(x=np.log2(fold_change_threshold), color=COLORS['deep_blue'], linestyle='--', alpha=0.7)
        ax.axvline(x=-np.log2(fold_change_threshold), color=COLORS['deep_blue'], linestyle='--', alpha=0.7)
        
        # 标注显著差异点
        significant_points = results_df[results_df['significant']]
        for _, point in significant_points.iterrows():
            ax.annotate(point['variable'], 
                       (point['log2_fold_change'], point['log10_p_value']),
                       xytext=(5, 5), textcoords='offset points',
                       fontsize=8, alpha=0.8)
        
        ax.set_xlabel('Log₂(倍数变化)', fontsize=10)
        ax.set_ylabel('-Log₁₀(p值)', fontsize=10)
        ax.set_title(f'{dataset_name} - 火山图\n({groups[0]} vs {groups[1]})', 
                    fontsize=11, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        plt.tight_layout()
        
        # 保存图像
        output_file = self.figures_dir / f"{dataset_name}_volcano_plot.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"火山图已保存: {output_file}")
        print(f"发现 {len(significant_points)} 个显著差异变量")
        
    def create_violin_plot(self, df: pd.DataFrame, dataset_name: str,
                          group_col: str = None, value_cols: List[str] = None):
        """
        创建小提琴图，对比多组均值和分布特征
        
        Args:
            df: 数据框
            dataset_name: 数据集名称
            group_col: 分组列名
            value_cols: 数值列名列表
        """
        # 自动选择分组列
        if group_col is None:
            categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
            if not categorical_cols:
                print(f"数据集 {dataset_name} 没有分类列，无法创建小提琴图")
                return
            group_col = categorical_cols[0]
            
        # 自动选择数值列
        if value_cols is None:
            value_cols = df.select_dtypes(include=[np.number]).columns.tolist()[:4]  # 最多4个
            
        if not value_cols:
            return
            
        n_plots = len(value_cols)
        n_cols = min(2, n_plots)
        n_rows = (n_plots + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=FIGURE_SIZES['double_column'], dpi=300)
        if n_plots == 1:
            axes = [axes]
        elif n_rows == 1:
            axes = axes if n_cols > 1 else [axes]
        else:
            axes = axes.flatten()
            
        colors = [COLORS['deep_blue'], COLORS['light_orange'], COLORS['red'], COLORS['light_blue']]
        
        for i, col in enumerate(value_cols):
            if i >= len(axes):
                break
                
            ax = axes[i]
            
            # 创建小提琴图
            parts = ax.violinplot([df[df[group_col] == group][col].dropna() 
                                  for group in df[group_col].unique()],
                                 positions=range(len(df[group_col].unique())),
                                 showmeans=True, showmedians=True)
            
            # 设置颜色
            for j, pc in enumerate(parts['bodies']):
                pc.set_facecolor(colors[j % len(colors)])
                pc.set_alpha(0.7)
                
            # 设置样式
            ax.set_xticks(range(len(df[group_col].unique())))
            ax.set_xticklabels(df[group_col].unique(), rotation=45)
            ax.set_ylabel(col, fontsize=9)
            ax.set_title(f'{col} 分布对比', fontsize=10)
            ax.grid(True, alpha=0.3)
            
        # 隐藏多余的子图
        for i in range(len(value_cols), len(axes)):
            axes[i].set_visible(False)
            
        plt.suptitle(f'{dataset_name} - 小提琴图分析', fontsize=12, fontweight='bold')
        plt.tight_layout()
        
        output_file = self.figures_dir / f"{dataset_name}_violin_plot.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"小提琴图已保存: {output_file}")
        
    def create_grouped_bar_plot(self, df: pd.DataFrame, dataset_name: str,
                               group_col: str = None, value_cols: List[str] = None):
        """
        创建分组条形图，多维度数据对比
        
        Args:
            df: 数据框
            dataset_name: 数据集名称
            group_col: 分组列名
            value_cols: 数值列名列表
        """
        # 自动选择分组列
        if group_col is None:
            categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
            if not categorical_cols:
                print(f"数据集 {dataset_name} 没有分类列，无法创建分组条形图")
                return
            group_col = categorical_cols[0]
            
        # 自动选择数值列
        if value_cols is None:
            value_cols = df.select_dtypes(include=[np.number]).columns.tolist()[:5]  # 最多5个
            
        if not value_cols:
            return
            
        # 计算各组均值
        grouped_means = df.groupby(group_col)[value_cols].mean()
        grouped_std = df.groupby(group_col)[value_cols].std()
        
        fig, ax = plt.subplots(figsize=FIGURE_SIZES['double_column'], dpi=300)
        
        # 设置条形图参数
        x = np.arange(len(grouped_means.index))
        width = 0.8 / len(value_cols)
        colors = [COLORS['deep_blue'], COLORS['light_blue'], COLORS['light_orange'], 
                 COLORS['red'], COLORS['light_red']]
        
        # 绘制分组条形图
        for i, col in enumerate(value_cols):
            offset = (i - len(value_cols)/2 + 0.5) * width
            bars = ax.bar(x + offset, grouped_means[col], width, 
                         yerr=grouped_std[col], capsize=3,
                         label=col, color=colors[i % len(colors)], alpha=0.8)
            
            # 添加数值标签
            for j, bar in enumerate(bars):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + grouped_std[col].iloc[j],
                       f'{height:.1f}', ha='center', va='bottom', fontsize=8)
        
        ax.set_xlabel(group_col, fontsize=10)
        ax.set_ylabel('均值', fontsize=10)
        ax.set_title(f'{dataset_name} - 分组条形图', fontsize=12, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(grouped_means.index, rotation=45)
        ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        
        output_file = self.figures_dir / f"{dataset_name}_grouped_bar_plot.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"分组条形图已保存: {output_file}")
        
    def create_facet_plot(self, df: pd.DataFrame, dataset_name: str,
                         facet_col: str = None, x_col: str = None, y_col: str = None):
        """
        创建多面板图，支持按指定维度自动分面
        
        Args:
            df: 数据框
            dataset_name: 数据集名称
            facet_col: 分面列名
            x_col: x轴列名
            y_col: y轴列名
        """
        # 自动选择分面列
        if facet_col is None:
            categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
            if not categorical_cols:
                print(f"数据集 {dataset_name} 没有分类列，无法创建分面图")
                return
            facet_col = categorical_cols[0]
            
        # 自动选择x和y列
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if len(numeric_cols) < 2:
            print(f"数据集 {dataset_name} 数值列不足，无法创建分面图")
            return
            
        if x_col is None:
            x_col = numeric_cols[0]
        if y_col is None:
            y_col = numeric_cols[1]
            
        # 获取分面类别
        facet_categories = df[facet_col].unique()
        n_facets = len(facet_categories)
        
        # 计算子图布局
        n_cols = min(3, n_facets)
        n_rows = (n_facets + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=FIGURE_SIZES['double_column'], dpi=300)
        if n_facets == 1:
            axes = [axes]
        elif n_rows == 1:
            axes = axes if n_cols > 1 else [axes]
        else:
            axes = axes.flatten()
            
        colors = [COLORS['deep_blue'], COLORS['light_orange'], COLORS['red']]
        
        for i, category in enumerate(facet_categories):
            if i >= len(axes):
                break
                
            ax = axes[i]
            subset = df[df[facet_col] == category]
            
            # 绘制散点图
            ax.scatter(subset[x_col], subset[y_col], 
                      color=colors[i % len(colors)], alpha=0.6, s=30)
            
            # 添加趋势线
            if len(subset) > 2:
                z = np.polyfit(subset[x_col].dropna(), subset[y_col].dropna(), 1)
                p = np.poly1d(z)
                ax.plot(subset[x_col], p(subset[x_col]), 
                       color=COLORS['red'], linestyle='--', alpha=0.8)
                
                # 计算相关系数
                corr, p_val = stats.pearsonr(subset[x_col].dropna(), subset[y_col].dropna())
                ax.text(0.05, 0.95, f'r={corr:.3f}\np={p_val:.3f}', 
                       transform=ax.transAxes, fontsize=8,
                       verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
            
            ax.set_xlabel(x_col, fontsize=9)
            ax.set_ylabel(y_col, fontsize=9)
            ax.set_title(f'{category}', fontsize=10)
            ax.grid(True, alpha=0.3)
            
        # 隐藏多余的子图
        for i in range(n_facets, len(axes)):
            axes[i].set_visible(False)
            
        plt.suptitle(f'{dataset_name} - 分面散点图 (按{facet_col}分组)', 
                    fontsize=12, fontweight='bold')
        plt.tight_layout()
        
        output_file = self.figures_dir / f"{dataset_name}_facet_plot.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"分面图已保存: {output_file}")
        
    def create_pca_plot(self, df: pd.DataFrame, dataset_name: str,
                       group_col: str = None, n_components: int = 2):
        """
        创建PCA降维可视化图
        
        Args:
            df: 数据框
            dataset_name: 数据集名称
            group_col: 分组列名
            n_components: 主成分数量
        """
        # 选择数值列进行PCA
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if len(numeric_cols) < 2:
            print(f"数据集 {dataset_name} 数值列不足，无法进行PCA分析")
            return
            
        # 准备数据
        X = df[numeric_cols].dropna()
        if len(X) < 10:
            print(f"数据集 {dataset_name} 样本数量不足，无法进行PCA分析")
            return
            
        # 标准化数据
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # 进行PCA
        pca = PCA(n_components=n_components)
        X_pca = pca.fit_transform(X_scaled)
        
        # 创建PCA图
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=FIGURE_SIZES['double_column'], dpi=300)
        
        # 左图：PCA散点图
        if group_col and group_col in df.columns:
            # 按组着色
            groups = df[group_col].dropna().unique()
            colors = [COLORS['deep_blue'], COLORS['light_orange'], COLORS['red'], COLORS['light_blue']]
            
            for i, group in enumerate(groups):
                mask = df[group_col] == group
                mask = mask[X.index]  # 对齐索引
                if mask.sum() > 0:
                    ax1.scatter(X_pca[mask, 0], X_pca[mask, 1], 
                              c=colors[i % len(colors)], label=group, alpha=0.7, s=50)
            ax1.legend()
        else:
            ax1.scatter(X_pca[:, 0], X_pca[:, 1], c=COLORS['deep_blue'], alpha=0.7, s=50)
            
        ax1.set_xlabel(f'PC1 ({pca.explained_variance_ratio_[0]:.1%} 方差)', fontsize=10)
        ax1.set_ylabel(f'PC2 ({pca.explained_variance_ratio_[1]:.1%} 方差)', fontsize=10)
        ax1.set_title('PCA 散点图', fontsize=11)
        ax1.grid(True, alpha=0.3)
        
        # 右图：方差解释比例
        pc_range = range(1, min(len(numeric_cols), 10) + 1)
        pca_full = PCA(n_components=min(len(numeric_cols), 10))
        pca_full.fit(X_scaled)
        
        ax2.bar(pc_range, pca_full.explained_variance_ratio_[:len(pc_range)], 
               color=COLORS['light_blue'], alpha=0.8)
        ax2.set_xlabel('主成分', fontsize=10)
        ax2.set_ylabel('方差解释比例', fontsize=10)
        ax2.set_title('主成分方差贡献', fontsize=11)
        ax2.grid(True, alpha=0.3, axis='y')
        
        # 添加累积方差解释比例
        cumsum = np.cumsum(pca_full.explained_variance_ratio_[:len(pc_range)])
        ax2_twin = ax2.twinx()
        ax2_twin.plot(pc_range, cumsum, color=COLORS['red'], marker='o', linewidth=2)
        ax2_twin.set_ylabel('累积方差解释比例', fontsize=10, color=COLORS['red'])
        ax2_twin.tick_params(axis='y', labelcolor=COLORS['red'])
        
        plt.suptitle(f'{dataset_name} - PCA 降维分析', fontsize=12, fontweight='bold')
        plt.tight_layout()
        
        output_file = self.figures_dir / f"{dataset_name}_pca_plot.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"PCA图已保存: {output_file}")
        print(f"前两个主成分解释了 {pca.explained_variance_ratio_[:2].sum():.1%} 的方差")
        
    def generate_all_advanced_plots(self, df: pd.DataFrame, dataset_name: str):
        """
        为数据集生成所有高级可视化图表
        
        Args:
            df: 数据框
            dataset_name: 数据集名称
        """
        print(f"开始为数据集 {dataset_name} 生成高级可视化图表...")
        
        try:
            self.create_volcano_plot(df, dataset_name)
        except Exception as e:
            print(f"火山图生成失败: {str(e)}")
            
        try:
            self.create_violin_plot(df, dataset_name)
        except Exception as e:
            print(f"小提琴图生成失败: {str(e)}")
            
        try:
            self.create_grouped_bar_plot(df, dataset_name)
        except Exception as e:
            print(f"分组条形图生成失败: {str(e)}")
            
        try:
            self.create_facet_plot(df, dataset_name)
        except Exception as e:
            print(f"分面图生成失败: {str(e)}")
            
        try:
            self.create_pca_plot(df, dataset_name)
        except Exception as e:
            print(f"PCA图生成失败: {str(e)}")
            
        print(f"数据集 {dataset_name} 的高级可视化图表生成完成")


def main():
    """测试高级可视化功能"""
    from pathlib import Path
    import pandas as pd
    
    # 测试数据
    data_dir = Path(__file__).parent
    output_dir = data_dir / "test_output"
    output_dir.mkdir(exist_ok=True)
    
    # 创建可视化器
    visualizer = AdvancedVisualizations(output_dir)
    
    # 加载测试数据
    test_file = data_dir / "student-habits-and-academic-performance-dataset" / "student-habits-and-academic-performance-dataset_sample.csv"
    if test_file.exists():
        df = pd.read_csv(test_file)
        visualizer.generate_all_advanced_plots(df, "test_dataset")
        print("测试完成！")
    else:
        print("测试数据文件不存在")


if __name__ == "__main__":
    main()