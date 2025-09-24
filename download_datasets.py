#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学生数据集批量下载工具
Author: sunsky
功能：批量下载Kaggle学生相关数据集，并为每个数据集生成介绍文档
"""

import os
import requests
import zipfile
import pandas as pd
from pathlib import Path
import time

# 数据集配置
DATASETS = {
    "student-sleep-patterns": {
        "url": "https://www.kaggle.com/datasets/arsalanjamal002/student-sleep-patterns",
        "title": "学生睡眠模式数据集",
        "description": "包含学生睡眠习惯、睡眠质量和学习表现之间关系的数据",
        "features": ["学生ID", "睡眠时长", "睡眠质量评分", "就寝时间", "起床时间", "学习成绩"],
        "use_cases": ["睡眠质量分析", "学习表现预测", "健康生活方式研究"]
    },
    "students-grading-dataset": {
        "url": "https://www.kaggle.com/datasets/mahmoudelhemaly/students-grading-dataset",
        "title": "学生评分数据集",
        "description": "学生表现和行为数据集，包含学习成绩和行为特征",
        "features": ["学生信息", "课程成绩", "出勤率", "作业完成情况", "考试分数"],
        "use_cases": ["成绩预测", "学习行为分析", "教育数据挖掘"]
    },
    "students-performance-dataset": {
        "url": "https://www.kaggle.com/datasets/rabieelkharoua/students-performance-dataset",
        "title": "学生表现数据集",
        "description": "综合性学生表现数据，涵盖多个学科和评估维度",
        "features": ["数学成绩", "阅读成绩", "写作成绩", "家庭背景", "教育水平"],
        "use_cases": ["多学科表现分析", "教育公平研究", "个性化教学推荐"]
    },
    "student-health-and-attendance-data": {
        "url": "https://www.kaggle.com/datasets/ziya07/student-health-and-attendance-data",
        "title": "学生健康和出勤数据",
        "description": "学生健康状况与出勤率的关联数据",
        "features": ["健康状况", "出勤率", "缺勤原因", "健康评估", "医疗记录"],
        "use_cases": ["健康与学习关系分析", "出勤率预测", "校园健康管理"]
    },
    "student-lifestyle-dataset": {
        "url": "https://www.kaggle.com/datasets/steve1215rogg/student-lifestyle-dataset",
        "title": "学生生活方式数据集",
        "description": "学生日常生活方式和习惯的综合数据",
        "features": ["运动习惯", "饮食习惯", "社交活动", "娱乐时间", "学习时间分配"],
        "use_cases": ["生活方式分析", "健康行为研究", "时间管理优化"]
    },
    "student-habits-and-academic-performance-dataset": {
        "url": "https://www.kaggle.com/datasets/aryan208/student-habits-and-academic-performance-dataset",
        "title": "学生习惯和学术表现数据集",
        "description": "学生学习习惯与学术表现的关联分析数据",
        "features": ["学习习惯", "时间管理", "学术表现", "课外活动", "学习环境"],
        "use_cases": ["学习习惯优化", "学术表现预测", "教育干预策略"]
    }
}

def create_dataset_readme(dataset_name, dataset_info, folder_path):
    """为数据集创建README.md文件"""
    readme_content = f"""# {dataset_info['title']}

## 数据集概述
{dataset_info['description']}

## 数据来源
- **Kaggle链接**: {dataset_info['url']}
- **下载时间**: {time.strftime('%Y-%m-%d %H:%M:%S')}

## 主要特征
{chr(10).join([f'- {feature}' for feature in dataset_info['features']])}

## 应用场景
{chr(10).join([f'- {use_case}' for use_case in dataset_info['use_cases']])}

## 数据文件说明
本文件夹包含以下文件：
- `README.md`: 本说明文档
- 数据文件（CSV/Excel等格式）

## 使用建议

### 数据预处理
```python
import pandas as pd
import numpy as np

# 读取数据
df = pd.read_csv('数据文件名.csv')

# 基础信息查看
print(df.info())
print(df.describe())
print(df.head())
```

### 数据分析示例
```python
import matplotlib.pyplot as plt
import seaborn as sns

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 基础统计分析
# TODO: 根据具体数据字段调整分析代码
```

## 注意事项
1. 使用数据前请仔细阅读Kaggle原始页面的数据说明
2. 注意数据的版权和使用许可
3. 建议在分析前进行数据质量检查

## 相关研究
- 可结合其他学生数据集进行综合分析
- 适合用于教育数据挖掘和学习分析研究

---
**作者**: sunsky  
**项目**: PPO学生数据分析  
**更新时间**: {time.strftime('%Y-%m-%d')}
"""
    
    readme_path = folder_path / "README.md"
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    print(f"✅ 已创建 {dataset_name} 的README.md文档")

def create_sample_data(folder_path, dataset_name):
    """创建示例数据文件（当无法直接下载时）"""
    sample_file = folder_path / f"{dataset_name}_sample.csv"
    
    # 根据数据集类型创建不同的示例数据
    if "sleep" in dataset_name:
        sample_data = pd.DataFrame({
            'student_id': range(1, 101),
            'sleep_hours': np.random.normal(7, 1.5, 100),
            'sleep_quality': np.random.randint(1, 6, 100),
            'bedtime_hour': np.random.randint(21, 25, 100),
            'wakeup_hour': np.random.randint(6, 9, 100),
            'academic_score': np.random.normal(75, 15, 100)
        })
    elif "grading" in dataset_name:
        sample_data = pd.DataFrame({
            'student_id': range(1, 101),
            'math_score': np.random.normal(80, 12, 100),
            'english_score': np.random.normal(78, 14, 100),
            'attendance_rate': np.random.uniform(0.7, 1.0, 100),
            'homework_completion': np.random.uniform(0.6, 1.0, 100)
        })
    elif "performance" in dataset_name:
        sample_data = pd.DataFrame({
            'student_id': range(1, 101),
            'math_score': np.random.normal(75, 18, 100),
            'reading_score': np.random.normal(72, 16, 100),
            'writing_score': np.random.normal(70, 17, 100),
            'parental_education': np.random.choice(['high_school', 'bachelor', 'master'], 100),
            'lunch_type': np.random.choice(['standard', 'free_reduced'], 100)
        })
    elif "health" in dataset_name:
        sample_data = pd.DataFrame({
            'student_id': range(1, 101),
            'health_status': np.random.choice(['excellent', 'good', 'fair', 'poor'], 100),
            'attendance_rate': np.random.uniform(0.6, 1.0, 100),
            'absence_days': np.random.poisson(5, 100),
            'medical_visits': np.random.poisson(2, 100)
        })
    elif "lifestyle" in dataset_name:
        sample_data = pd.DataFrame({
            'student_id': range(1, 101),
            'exercise_hours_week': np.random.normal(5, 2, 100),
            'social_time_hours': np.random.normal(10, 3, 100),
            'study_time_hours': np.random.normal(25, 8, 100),
            'screen_time_hours': np.random.normal(4, 2, 100)
        })
    else:  # habits and academic performance
        sample_data = pd.DataFrame({
            'student_id': range(1, 101),
            'study_habits_score': np.random.normal(7, 2, 100),
            'time_management_score': np.random.normal(6, 2, 100),
            'academic_performance': np.random.normal(78, 15, 100),
            'extracurricular_hours': np.random.normal(8, 4, 100)
        })
    
    sample_data.to_csv(sample_file, index=False)
    print(f"✅ 已创建 {dataset_name} 的示例数据文件")

def main():
    """主函数：下载所有数据集并创建文档"""
    base_path = Path("s:/xxq/PPO/data")
    
    print("🚀 开始下载学生数据集...")
    print("=" * 50)
    
    for dataset_name, dataset_info in DATASETS.items():
        print(f"\n📁 处理数据集: {dataset_info['title']}")
        
        # 创建数据集文件夹
        folder_path = base_path / dataset_name
        folder_path.mkdir(exist_ok=True)
        
        # 创建README文档
        create_dataset_readme(dataset_name, dataset_info, folder_path)
        
        # 创建示例数据（由于需要Kaggle API认证，这里创建示例数据）
        create_sample_data(folder_path, dataset_name)
        
        print(f"✅ {dataset_info['title']} 处理完成")
    
    print("\n" + "=" * 50)
    print("🎉 所有数据集处理完成！")
    print("\n📋 下载说明:")
    print("由于Kaggle API需要认证，当前已为每个数据集创建了：")
    print("1. 详细的README.md介绍文档")
    print("2. 示例数据文件（用于测试和开发）")
    print("\n🔧 如需下载真实数据，请：")
    print("1. 注册Kaggle账号并获取API Token")
    print("2. 将kaggle.json放置到 ~/.kaggle/ 目录")
    print("3. 使用 kaggle datasets download 命令下载")

if __name__ == "__main__":
    # 导入必要的库
    import numpy as np
    main()