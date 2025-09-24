#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
专业数据分析主程序 - 学生数据集分析系统
Author: sunsky
Created: 2025-01-25
TODO: 增加命令行参数支持，实现批量数据集分析

功能说明：
- 整合数据分析工具包和高级可视化功能
- 支持配置文件驱动的分析流程
- 自动生成专业分析报告
- 完整的日志记录和错误处理
"""

import os
import sys
import argparse
import yaml
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
import warnings

# 导入自定义模块
from data_analysis_toolkit import DataAnalysisToolkit
from advanced_visualizations import AdvancedVisualizations

# 抑制警告
warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', category=UserWarning)

class DataAnalysisRunner:
    """
    数据分析运行器
    
    主要功能：
    1. 配置文件解析和验证
    2. 分析流程协调和管理
    3. 结果整合和报告生成
    4. 错误处理和日志记录
    """
    
    def __init__(self, config_path: str = None, data_dir: str = None):
        """
        初始化分析运行器
        
        Args:
            config_path: 配置文件路径
            data_dir: 数据目录路径
        """
        self.config_path = config_path or "analysis_config.yaml"
        self.data_dir = Path(data_dir) if data_dir else Path.cwd()
        self.config = {}
        self.logger = None
        self.analyzer = None
        self.visualizer = None
        self.results = {}
        
        # 初始化组件
        self._load_config()
        self._setup_logging()
        self._initialize_components()
        
    def _load_config(self):
        """加载配置文件"""
        config_file = Path(self.config_path)
        if not config_file.exists():
            print(f"配置文件 {self.config_path} 不存在，使用默认配置")
            self.config = self._get_default_config()
            return
            
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f)
            print(f"成功加载配置文件: {self.config_path}")
        except Exception as e:
            print(f"加载配置文件失败: {str(e)}")
            self.config = self._get_default_config()
            
    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            'analysis': {
                'log_level': 'INFO',
                'statistical_tests': {
                    'significance_level': 0.05,
                    'outlier_threshold': 1.5
                }
            },
            'visualization': {
                'output': {
                    'dpi': 300,
                    'format': 'png'
                }
            },
            'report': {
                'formats': ['markdown']
            }
        }
        
    def _setup_logging(self):
        """设置日志系统"""
        log_level = self.config.get('analysis', {}).get('log_level', 'INFO')
        
        # 创建日志目录
        log_dir = self.data_dir / "logs"
        log_dir.mkdir(exist_ok=True)
        
        # 配置日志
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(
                    log_dir / f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log",
                    encoding='utf-8'
                ),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger('DataAnalysisRunner')
        self.logger.info("数据分析系统启动")
        
    def _initialize_components(self):
        """初始化分析组件"""
        try:
            # 初始化数据分析工具包
            log_level = self.config.get('analysis', {}).get('log_level', 'INFO')
            self.analyzer = DataAnalysisToolkit(str(self.data_dir), log_level)
            
            # 初始化高级可视化器
            self.visualizer = AdvancedVisualizations(self.analyzer.results_dir)
            
            self.logger.info("分析组件初始化完成")
            
        except Exception as e:
            self.logger.error(f"组件初始化失败: {str(e)}")
            raise
            
    def run_complete_analysis(self, dataset_names: List[str] = None) -> Dict[str, Any]:
        """
        运行完整的数据分析流程
        
        Args:
            dataset_names: 要分析的数据集名称列表，None表示分析所有数据集
            
        Returns:
            分析结果字典
        """
        self.logger.info("开始完整数据分析流程")
        
        try:
            # 1. 加载数据集
            self.logger.info("步骤1: 加载数据集")
            datasets = self.analyzer.load_datasets()
            
            if not datasets:
                self.logger.error("未找到任何数据集")
                return {}
                
            # 过滤指定的数据集
            if dataset_names:
                datasets = {name: df for name, df in datasets.items() 
                           if name in dataset_names}
                
            self.logger.info(f"将分析 {len(datasets)} 个数据集")
            
            # 2. 基础统计分析
            self.logger.info("步骤2: 基础统计分析")
            basic_results = {}
            for dataset_name, df in datasets.items():
                self.logger.info(f"分析数据集: {dataset_name}")
                result = self.analyzer.analyze_dataset(dataset_name)
                basic_results[dataset_name] = result
                
            # 3. 高级可视化分析
            self.logger.info("步骤3: 高级可视化分析")
            for dataset_name, df in datasets.items():
                self.logger.info(f"生成高级图表: {dataset_name}")
                try:
                    self.visualizer.generate_all_advanced_plots(df, dataset_name)
                except Exception as e:
                    self.logger.warning(f"数据集 {dataset_name} 高级可视化失败: {str(e)}")
                    
            # 4. 生成综合报告
            self.logger.info("步骤4: 生成综合报告")
            self._generate_comprehensive_report(basic_results, datasets)
            
            # 5. 保存分析结果
            self.results = basic_results
            self._save_analysis_summary()
            
            self.logger.info("完整数据分析流程完成")
            return basic_results
            
        except Exception as e:
            self.logger.error(f"分析流程执行失败: {str(e)}")
            raise
            
    def _generate_comprehensive_report(self, results: Dict[str, Any], 
                                     datasets: Dict[str, Any]):
        """生成综合分析报告"""
        report_file = self.analyzer.results_dir / "comprehensive_analysis_report.md"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            # 报告标题和基本信息
            f.write("# 学生数据集综合分析报告\n\n")
            f.write(f"**分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**分析者**: sunsky\n\n")
            f.write(f"**数据集数量**: {len(results)}\n\n")
            f.write("---\n\n")
            
            # 执行摘要
            f.write("## 执行摘要\n\n")
            f.write("本报告对多个学生相关数据集进行了全面的统计分析和可视化展示，")
            f.write("包括描述性统计、相关性分析、分布检验和高级可视化图表。\n\n")
            
            # 数据集概览
            f.write("## 数据集概览\n\n")
            f.write("| 数据集名称 | 样本数 | 特征数 | 数值型特征 | 分类型特征 | 缺失值列数 |\n")
            f.write("|-----------|--------|--------|------------|------------|------------|\n")
            
            for dataset_name, result in results.items():
                missing_cols = len(result.get('missing_values', {}))
                f.write(f"| {dataset_name} | {result['shape'][0]} | {result['shape'][1]} | "
                       f"{len(result['numeric_columns'])} | {len(result['categorical_columns'])} | "
                       f"{missing_cols} |\n")
            f.write("\n")
            
            # 详细分析结果
            for dataset_name, result in results.items():
                f.write(f"## {dataset_name} 详细分析\n\n")
                
                # 数据基本信息
                f.write("### 数据基本信息\n\n")
                f.write(f"- **数据形状**: {result['shape'][0]} 行 × {result['shape'][1]} 列\n")
                f.write(f"- **数值型列**: {', '.join(result['numeric_columns'])}\n")
                f.write(f"- **分类型列**: {', '.join(result['categorical_columns'])}\n\n")
                
                # 缺失值分析
                if result['missing_values']:
                    f.write("### 缺失值分析\n\n")
                    for col, missing_info in result['missing_values'].items():
                        f.write(f"- **{col}**: {missing_info['count']} 个缺失值 "
                               f"({missing_info['percentage']:.1f}%)\n")
                    f.write("\n")
                else:
                    f.write("### 缺失值分析\n\n")
                    f.write("✅ 数据集无缺失值\n\n")
                
                # 数值型变量统计
                if result['numeric_columns']:
                    f.write("### 数值型变量统计摘要\n\n")
                    f.write("| 变量名 | 均值 | 中位数 | 标准差 | 最小值 | 最大值 | 异常值数量 |\n")
                    f.write("|--------|------|--------|--------|--------|--------|------------|\n")
                    
                    for col in result['numeric_columns']:
                        if col in result['statistics']:
                            stats = result['statistics'][col]
                            f.write(f"| {col} | {stats['mean']:.2f} | {stats['median']:.2f} | "
                                   f"{stats['std']:.2f} | {stats['min']:.2f} | {stats['max']:.2f} | "
                                   f"{stats['outliers']['count']} |\n")
                    f.write("\n")
                
                # 分类型变量统计
                if result['categorical_columns']:
                    f.write("### 分类型变量统计摘要\n\n")
                    for col in result['categorical_columns']:
                        if col in result['statistics']:
                            stats = result['statistics'][col]
                            f.write(f"**{col}**:\n")
                            f.write(f"- 唯一值数量: {stats['unique_count']}\n")
                            f.write(f"- 最频繁值: {stats['most_frequent']} "
                                   f"(出现 {stats['most_frequent_count']} 次)\n")
                            f.write("- 值分布:\n")
                            for value, count in list(stats['value_counts'].items())[:5]:
                                f.write(f"  - {value}: {count}\n")
                            f.write("\n")
                
                # 图表引用
                f.write("### 可视化图表\n\n")
                f.write("本数据集生成的专业图表包括：\n\n")
                f.write("1. **箱线图** - 展示数据分布和异常值\n")
                f.write("2. **直方图** - 检验数据正态性\n")
                f.write("3. **相关性热图** - 显示变量间相关关系\n")
                f.write("4. **散点图** - 展示变量间关系趋势\n")
                f.write("5. **火山图** - 标注显著差异点（如适用）\n")
                f.write("6. **小提琴图** - 对比分组分布特征\n")
                f.write("7. **PCA降维图** - 主成分分析结果\n\n")
                
                # 关键发现
                f.write("### 关键发现\n\n")
                
                # 异常值发现
                outlier_vars = []
                for col in result['numeric_columns']:
                    if col in result['statistics']:
                        outlier_count = result['statistics'][col]['outliers']['count']
                        if outlier_count > 0:
                            outlier_vars.append((col, outlier_count, 
                                               result['statistics'][col]['outliers']['percentage']))
                
                if outlier_vars:
                    f.write("**异常值检测**:\n")
                    for var, count, pct in outlier_vars:
                        f.write(f"- {var}: 检测到 {count} 个异常值 ({pct:.1f}%)\n")
                    f.write("\n")
                
                # 正态性检验结果
                normal_vars = []
                non_normal_vars = []
                for col in result['numeric_columns']:
                    if col in result['statistics'] and 'normality_test' in result['statistics'][col]:
                        if result['statistics'][col]['normality_test']['is_normal']:
                            normal_vars.append(col)
                        else:
                            non_normal_vars.append(col)
                
                if normal_vars or non_normal_vars:
                    f.write("**正态性检验**:\n")
                    if normal_vars:
                        f.write(f"- 符合正态分布: {', '.join(normal_vars)}\n")
                    if non_normal_vars:
                        f.write(f"- 不符合正态分布: {', '.join(non_normal_vars)}\n")
                    f.write("\n")
                
                f.write("---\n\n")
            
            # 总结和建议
            f.write("## 总结和建议\n\n")
            f.write("### 数据质量评估\n\n")
            
            total_missing = sum(len(result.get('missing_values', {})) for result in results.values())
            if total_missing == 0:
                f.write("✅ **数据完整性良好**: 所有数据集均无缺失值\n\n")
            else:
                f.write(f"⚠️ **数据完整性**: 共发现 {total_missing} 个变量存在缺失值，建议进行适当的缺失值处理\n\n")
            
            f.write("### 分析建议\n\n")
            f.write("1. **数据预处理**: 对检测到的异常值进行进一步验证和处理\n")
            f.write("2. **特征工程**: 基于相关性分析结果，考虑特征选择和组合\n")
            f.write("3. **模型建议**: 根据数据分布特征选择合适的统计模型\n")
            f.write("4. **深入分析**: 可进一步进行聚类分析、回归分析等高级统计方法\n\n")
            
            # 技术说明
            f.write("## 技术说明\n\n")
            f.write("### 分析方法\n\n")
            f.write("- **描述性统计**: 均值、中位数、标准差、四分位数等\n")
            f.write("- **异常值检测**: 基于IQR方法（1.5倍四分位距）\n")
            f.write("- **正态性检验**: Shapiro-Wilk检验\n")
            f.write("- **相关性分析**: Pearson相关系数\n")
            f.write("- **可视化**: IEEE标准配色和尺寸规范\n\n")
            
            f.write("### 软件环境\n\n")
            f.write("- **Python版本**: 3.8+\n")
            f.write("- **主要依赖**: pandas, numpy, matplotlib, seaborn, scipy, scikit-learn\n")
            f.write("- **可视化样式**: SciencePlots (IEEE标准)\n\n")
            
            f.write("---\n\n")
            f.write(f"*报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")
            f.write("*Author: sunsky*\n")
            
        self.logger.info(f"综合分析报告已保存: {report_file}")
        
    def _save_analysis_summary(self):
        """保存分析摘要"""
        summary_file = self.analyzer.results_dir / "analysis_summary.json"
        
        summary = {
            'analysis_time': datetime.now().isoformat(),
            'config_used': self.config_path,
            'datasets_analyzed': list(self.results.keys()),
            'total_datasets': len(self.results),
            'output_directory': str(self.analyzer.results_dir),
            'analysis_status': 'completed'
        }
        
        import json
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
            
        self.logger.info(f"分析摘要已保存: {summary_file}")
        
    def run_single_dataset_analysis(self, dataset_name: str) -> Dict[str, Any]:
        """
        分析单个数据集
        
        Args:
            dataset_name: 数据集名称
            
        Returns:
            分析结果
        """
        return self.run_complete_analysis([dataset_name])
        
    def list_available_datasets(self) -> List[str]:
        """列出可用的数据集"""
        datasets = self.analyzer.load_datasets()
        return list(datasets.keys())
        
    def get_analysis_results(self) -> Dict[str, Any]:
        """获取分析结果"""
        return self.results


def main():
    """主程序入口"""
    parser = argparse.ArgumentParser(description='专业数据分析工具')
    parser.add_argument('--config', '-c', default='analysis_config.yaml',
                       help='配置文件路径')
    parser.add_argument('--data-dir', '-d', default='.',
                       help='数据目录路径')
    parser.add_argument('--datasets', '-ds', nargs='*',
                       help='指定要分析的数据集名称')
    parser.add_argument('--list', '-l', action='store_true',
                       help='列出可用的数据集')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='详细输出模式')
    
    args = parser.parse_args()
    
    try:
        # 创建分析运行器
        runner = DataAnalysisRunner(args.config, args.data_dir)
        
        # 列出数据集
        if args.list:
            datasets = runner.list_available_datasets()
            print("可用的数据集:")
            for i, dataset in enumerate(datasets, 1):
                print(f"  {i}. {dataset}")
            return
            
        # 运行分析
        print("开始数据分析...")
        results = runner.run_complete_analysis(args.datasets)
        
        if results:
            print(f"\n✅ 分析完成！")
            print(f"📊 共分析了 {len(results)} 个数据集")
            print(f"📁 结果保存在: {runner.analyzer.results_dir}")
            print(f"📋 查看综合报告: {runner.analyzer.results_dir}/comprehensive_analysis_report.md")
        else:
            print("❌ 分析失败，请检查数据目录和配置文件")
            
    except KeyboardInterrupt:
        print("\n⚠️ 用户中断分析")
    except Exception as e:
        print(f"❌ 分析过程中出现错误: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()