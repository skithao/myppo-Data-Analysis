# 数据分析工具包 (Data Analysis Toolkit)

**Author:** sunsky  
**创建时间:** 2025-09-24  
**版本:** 1.0.0

## 📋 项目概述

这是一个功能完整的数据分析工具包，专为学术研究和数据科学项目设计。工具包提供了从数据加载、统计分析到专业可视化的完整解决方案，特别适用于学生数据集分析、科研论文图表制作和数据探索性分析。

## ✨ 核心特性

### 🔍 数据总结功能
- **自动数据分析**：智能识别数据类型，自动生成描述性统计
- **缺失值检测**：全面的数据质量评估和缺失值分析
- **相关性分析**：自动计算变量间相关性并识别高相关性变量对
- **异常值识别**：基于IQR和Z-score的异常值检测
- **完整日志记录**：详细记录所有分析过程，便于结果追溯

### 📊 专业可视化功能

#### 基础图表
- **箱线图**：展示数据离散度并识别异常值
- **直方图**：检验数据正态分布特性，支持核密度估计
- **条形图**：呈现样本量/组别分布情况
- **分组条形图**：多维度分类数据对比分析
- **小提琴图**：结合箱线图和密度图的分布可视化

#### 高级图表
- **火山图**：分析差异倍数与统计显著性的关系
- **散点图+趋势线**：展示连续变量相关性，支持回归拟合
- **热图**：呈现多变量相关性矩阵，支持聚类排序
- **线图**：显示自变量梯度变化与因变量的依存关系

#### 复杂图表
- **多面板图**：按指定维度拆分子图，支持多种图表类型组合
- **桑基图**：可视化样本流转路径，支持交互式展示

### 🎨 专业设计规范
- **学术级配色**：采用专业的科研配色方案（#8ECFC9、#FFBE7A等）
- **中文字体支持**：优先使用Microsoft YaHei，确保中文显示效果
- **高分辨率输出**：300 DPI高质量图像，适合论文发表
- **统一样式**：所有图表遵循一致的设计规范，确保视觉协调

## 🚀 快速开始

### 环境要求
- Python 3.8+
- 推荐使用虚拟环境

### 安装依赖
```bash
pip install -r requirements.txt
```

### 基础使用示例

```python
from data_analysis_toolkit import DataAnalysisToolkit
import pandas as pd

# 创建分析器实例
analyzer = DataAnalysisToolkit()

# 加载数据
data = pd.read_csv('your_data.csv')
analyzer.load_data(data)

# 生成数据摘要
summary = analyzer.generate_summary()

# 创建可视化图表
analyzer.plot_boxplot('score', group_col='category')
analyzer.plot_scatter_with_trend('x_variable', 'y_variable')
analyzer.plot_heatmap(['var1', 'var2', 'var3'])

# 生成综合报告
report_path = analyzer.create_comprehensive_report()
```

### 运行演示程序
```bash
python demo_analysis.py
```

## 📁 项目结构

```
s:\xxq\PPO\data\
├── data_analysis_toolkit.py    # 主工具包
├── demo_analysis.py           # 演示脚本
├── config.yaml               # 配置文件
├── requirements.txt          # 依赖包列表
├── README.md                # 项目说明
├── plots/                   # 生成的图表文件
├── reports/                 # 分析报告
├── logs/                    # 日志文件
└── student-*/              # 学生数据集文件夹
    ├── README.md           # 数据集说明
    └── *_sample.csv        # 示例数据
```

## 🔧 配置说明

工具包通过 `config.yaml` 文件进行配置，支持自定义：

- **可视化样式**：配色方案、字体、图像尺寸
- **数据处理**：缺失值处理策略、异常值检测方法
- **统计分析**：显著性水平、相关性阈值
- **输出设置**：文件格式、命名规则、目录结构

## 📊 支持的图表类型

| 图表类型 | 功能描述 | 适用场景 |
|---------|---------|---------|
| 箱线图 | 显示数据分布和异常值 | 分组数据比较 |
| 直方图 | 展示数据分布形状 | 正态性检验 |
| 条形图 | 分类数据频数统计 | 类别分布分析 |
| 小提琴图 | 结合密度和分位数信息 | 分布形状对比 |
| 火山图 | 差异分析可视化 | 基因表达、实验对比 |
| 散点图 | 变量相关性分析 | 回归分析 |
| 热图 | 多变量相关性矩阵 | 特征选择 |
| 线图 | 趋势变化分析 | 时间序列 |
| 多面板图 | 多维度综合展示 | 探索性分析 |
| 桑基图 | 流程路径可视化 | 分类流转 |

## 🎯 使用场景

### 学术研究
- **论文图表制作**：生成符合学术标准的高质量图表
- **数据探索分析**：快速了解数据特征和分布
- **统计分析报告**：自动生成包含统计指标的分析报告

### 数据科学项目
- **特征工程**：通过可视化分析选择重要特征
- **模型验证**：可视化模型性能和预测结果
- **业务洞察**：从数据中发现业务规律和趋势

### 教学演示
- **统计学教学**：直观展示统计概念和方法
- **数据可视化课程**：提供完整的可视化案例
- **科研方法培训**：标准化的数据分析流程

## 📈 数据集支持

工具包特别针对学生相关数据集进行了优化，包括：

- **学生睡眠模式数据集**：睡眠质量与学习表现分析
- **学生评分数据集**：成绩分布和影响因素分析
- **学生表现数据集**：多维度表现评估
- **学生健康和出勤数据集**：健康状况与出勤率关联分析
- **学生生活方式数据集**：生活习惯对学习的影响
- **学生习惯和学术表现数据集**：行为模式与学术成就关系

## 🔍 高级功能

### 批量分析
```python
# 批量处理多个数据集
for dataset_path in dataset_paths:
    analyzer = DataAnalysisToolkit(output_dir=dataset_path)
    data = pd.read_csv(dataset_path / "data.csv")
    analyzer.load_data(data)
    analyzer.create_comprehensive_report()
```

### 自定义可视化
```python
# 多面板图配置
plot_configs = [
    {'plot_type': 'scatter', 'x_col': 'age', 'y_col': 'score'},
    {'plot_type': 'hist', 'x_col': 'grade'},
    {'plot_type': 'bar', 'x_col': 'category'}
]
analyzer.plot_multipanel(plot_configs)
```

### 桑基图流程分析
```python
# 可视化学生从专业到就业的流转
analyzer.plot_sankey('major', 'job_category', 
                    title='专业背景到就业方向流转分析')
```

## 📝 日志和报告

### 日志功能
- **完整记录**：所有分析步骤和结果都有详细日志
- **错误追踪**：异常情况的完整堆栈信息
- **性能监控**：分析耗时和内存使用情况

### 自动报告
- **Markdown格式**：结构化的分析报告
- **统计摘要**：关键统计指标汇总
- **数据质量评估**：缺失值、异常值分析
- **相关性分析**：变量间关系发现

## 🛠️ 扩展开发

### 添加新的图表类型
```python
def plot_custom_chart(self, data, **kwargs):
    """自定义图表方法"""
    # 实现自定义可视化逻辑
    pass
```

### 自定义统计分析
```python
def custom_statistical_test(self, data, **kwargs):
    """自定义统计检验"""
    # 实现统计分析逻辑
    pass
```

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进这个工具包：

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 创建Pull Request

## 📄 许可证

本项目采用MIT许可证，详见LICENSE文件。

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- **作者**：sunsky
- **项目地址**：`s:\xxq\PPO\data\`
- **创建时间**：2025-09-24

---

**💡 提示**：建议先运行 `demo_analysis.py` 来了解工具包的完整功能，然后根据自己的需求进行定制化使用。