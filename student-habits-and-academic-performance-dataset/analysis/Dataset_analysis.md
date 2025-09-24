# 学生习惯与学业表现数据集分析报告

**分析时间**: 2025-09-25  
**分析者**: sunsky  
**实验ID**: StudentAnalysis-20250925-V1  
**数据集**: student-habits-and-academic-performance-dataset  

---

## 执行摘要

本报告对学生习惯与学业表现数据集进行了全面的统计分析和可视化展示。数据集包含100个学生样本，涵盖数学、阅读、写作三门学科成绩以及家长教育背景和午餐类型等社会经济因素。分析发现学科成绩整体符合正态分布，家长教育水平以硕士学历为主，大部分学生享受免费或减价午餐。

## 数据集概览

### 基本信息

| 属性 | 值 |
|------|-----|
| **数据集名称** | student-habits-and-academic-performance-dataset |
| **样本数量** | 100 |
| **特征数量** | 6 |
| **数值型特征** | 4 (student_id, math_score, reading_score, writing_score) |
| **分类型特征** | 2 (parental_education, lunch_type) |
| **缺失值** | 0 |
| **数据完整性** | ✅ 100% |

### 数据结构流程图

```mermaid
graph TD
    A[学生数据集] --> B[数值型变量]
    A --> C[分类型变量]
    
    B --> D[学生ID<br/>student_id]
    B --> E[数学成绩<br/>math_score]
    B --> F[阅读成绩<br/>reading_score]
    B --> G[写作成绩<br/>writing_score]
    
    C --> H[家长教育水平<br/>parental_education]
    C --> I[午餐类型<br/>lunch_type]
    
    H --> H1[硕士 36%]
    H --> H2[高中 34%]
    H --> H3[学士 30%]
    
    I --> I1[免费/减价 60%]
    I --> I2[标准 40%]
    
    style A fill:#8ECFC9
    style B fill:#FFBE7A
    style C fill:#FA7F6F
```

## 数值型变量统计分析

### 描述性统计摘要

| 变量名 | 均值 | 中位数 | 标准差 | 最小值 | 最大值 | 异常值数量 | 正态性 |
|--------|------|--------|--------|--------|--------|------------|--------|
| **数学成绩** | 73.85 | 74.59 | 17.60 | 33.02 | 120.07 | 0 | ✅ 正态 |
| **阅读成绩** | 71.98 | 72.02 | 16.66 | 24.86 | 106.52 | 1 | ✅ 正态 |
| **写作成绩** | 66.30 | 66.35 | 14.78 | 31.20 | 103.21 | 0 | ✅ 正态 |

### 成绩分布特征

**![数值变量分布直方图](figures/student-habits-and-academic-performance-dataset_histogram.png)**

**图1**: 各学科成绩分布直方图，显示数学、阅读、写作成绩均呈现良好的正态分布特征

**![箱线图分析](figures/student-habits-and-academic-performance-dataset_boxplot.png)**

**图2**: 箱线图展示各学科成绩的分布范围和异常值情况，仅阅读成绩存在1个异常值

### 学科成绩相关性分析

**![相关性热图](figures/student-habits-and-academic-performance-dataset_correlation_heatmap.png)**

**图3**: 学科成绩相关性热图，采用IEEE标准配色方案 (#8ECFC9主色调)

#### 相关性发现

```mermaid
graph LR
    A[数学成绩] -.->|中等正相关| B[阅读成绩]
    B -.->|强正相关| C[写作成绩]
    A -.->|中等正相关| C
    
    style A fill:#8ECFC9
    style B fill:#FFBE7A
    style C fill:#FA7F6F
```

- **阅读-写作**: 最强相关性，表明语言能力的内在联系
- **数学-阅读**: 中等相关性，反映综合学习能力
- **数学-写作**: 中等相关性，显示逻辑思维与表达能力的关联

### 散点图关系分析

**![写作与阅读成绩散点图](figures/student-habits-and-academic-performance-dataset_scatter_writing_score_vs_reading_score.png)**

**图4**: 写作成绩与阅读成绩散点图，展示两者间的线性正相关关系

## 分类型变量分析

### 家长教育水平分布

| 教育水平 | 学生数量 | 占比 |
|----------|----------|------|
| **硕士 (master)** | 36 | 36.0% |
| **高中 (high_school)** | 34 | 34.0% |
| **学士 (bachelor)** | 30 | 30.0% |

### 午餐类型分布

| 午餐类型 | 学生数量 | 占比 |
|----------|----------|------|
| **免费/减价 (free_reduced)** | 60 | 60.0% |
| **标准 (standard)** | 40 | 40.0% |

### 分组对比分析

**![小提琴图](figures/student-habits-and-academic-performance-dataset_violin_plot.png)**

**图5**: 按家长教育水平分组的成绩分布小提琴图，展示不同教育背景下的成绩分布特征

**![分组条形图](figures/student-habits-and-academic-performance-dataset_grouped_bar_plot.png)**

**图6**: 分组条形图对比不同类别下的平均成绩表现

## 高级分析

### 主成分分析 (PCA)

**![PCA降维图](figures/student-habits-and-academic-performance-dataset_pca_plot.png)**

**图7**: PCA降维分析结果，前两个主成分解释了54.1%的数据方差

#### PCA结果解读

```mermaid
graph TD
    A[原始4维数据] --> B[PCA降维]
    B --> C[第一主成分<br/>解释方差: ~35%]
    B --> D[第二主成分<br/>解释方差: ~19%]
    
    C --> E[主要反映<br/>整体学业水平]
    D --> F[主要反映<br/>学科差异性]
    
    style A fill:#8ECFC9
    style B fill:#FFBE7A
    style C fill:#FA7F6F
    style D fill:#FA7F6F
```

### 分面分析

**![分面图](figures/student-habits-and-academic-performance-dataset_facet_plot.png)**

**图8**: 多维度分面图，同时展示家长教育水平和午餐类型对成绩的影响

## 关键发现与洞察

### 数据质量评估

✅ **数据完整性优秀**: 无缺失值，数据质量良好  
✅ **分布特征良好**: 三门学科成绩均符合正态分布  
⚠️ **异常值检测**: 阅读成绩存在1个异常值 (1.0%)，需进一步验证  

### 学业表现特征

1. **成绩水平**: 数学成绩最高 (均值73.85)，写作成绩相对较低 (均值66.30)
2. **学科关联**: 阅读与写作成绩高度相关，体现语言能力的一致性
3. **分布稳定**: 各学科标准差在15-18分之间，变异程度适中

### 社会经济因素

1. **教育背景多样**: 家长教育水平分布相对均衡，硕士学历略多
2. **经济状况**: 60%学生享受免费/减价午餐，反映样本的社会经济多样性

## 统计检验结果

### 正态性检验 (Shapiro-Wilk)

| 变量 | 统计量 | p值 | 结论 |
|------|--------|-----|------|
| **数学成绩** | 0.993 | 0.874 | 符合正态分布 |
| **阅读成绩** | 0.988 | 0.545 | 符合正态分布 |
| **写作成绩** | 0.987 | 0.410 | 符合正态分布 |

*注: 显著性水平α = 0.05*

### 异常值检测 (IQR方法)

```mermaid
graph LR
    A[IQR异常值检测] --> B[数学成绩: 0个]
    A --> C[阅读成绩: 1个]
    A --> D[写作成绩: 0个]
    
    C --> E[异常值: 24.86分<br/>占比: 1.0%]
    
    style A fill:#8ECFC9
    style C fill:#FA7F6F
    style E fill:#FF8884
```

## 建议与后续分析

### 数据预处理建议

1. **异常值处理**: 对阅读成绩中的异常值 (24.86分) 进行进一步验证
2. **特征工程**: 可考虑创建综合成绩指标或成绩排名变量
3. **分组分析**: 深入分析不同社会经济背景对成绩的影响

### 深入分析方向

1. **回归分析**: 建立家长教育水平、午餐类型对成绩影响的预测模型
2. **聚类分析**: 基于成绩模式对学生进行分类，识别不同学习类型
3. **方差分析**: 检验不同组别间成绩差异的统计显著性
4. **机器学习**: 构建成绩预测模型，识别影响学业表现的关键因素

### 教育政策启示

1. **个性化教学**: 根据学科相关性设计跨学科教学方案
2. **资源配置**: 关注免费/减价午餐学生群体的额外支持需求
3. **家庭教育**: 发挥家长教育背景对学生成绩的正向影响

## 技术说明

### 分析方法

- **描述性统计**: 均值、中位数、标准差、四分位数
- **异常值检测**: IQR方法 (1.5倍四分位距)
- **正态性检验**: Shapiro-Wilk检验
- **相关性分析**: Pearson相关系数
- **降维分析**: 主成分分析 (PCA)

### 可视化规范

- **配色方案**: IEEE标准配色 (#8ECFC9, #FFBE7A, #FA7F6F)
- **图像分辨率**: 300 DPI
- **字体**: SimHei (支持中文显示)
- **图表尺寸**: 符合学术论文标准

### 软件环境

- **Python版本**: 3.8+
- **核心依赖**: pandas, numpy, matplotlib, seaborn, scipy, scikit-learn
- **可视化样式**: SciencePlots (IEEE标准)

---

## 复现 Checklist

- [ ] 环境: Python 3.8+ + pandas 1.3+ + matplotlib 3.5+ + seaborn 0.11+
- [ ] 数据: 已加载 `student-habits-and-academic-performance-dataset_sample.csv`
- [ ] 代码: 执行 `python run_analysis.py --datasets student-habits-and-academic-performance-dataset`
- [ ] 输出: 检查 `analysis/figures/` 目录下的8个可视化图表
- [ ] 统计: 验证 `analysis/statistics/` 目录下的JSON统计文件

---

*报告生成时间: 2025-01-25*  
*Author: sunsky*  
*实验ID: StudentAnalysis-20250125-V1*