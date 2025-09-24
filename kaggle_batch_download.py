#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kaggle数据集批量下载脚本
Author: sunsky
Date: 2025-09-23
Description: 批量下载学生相关的Kaggle数据集
"""

import os
import subprocess
import sys
from pathlib import Path

# 数据集配置
DATASETS = [
    {
        'name': '学生睡眠模式数据集',
        'kaggle_id': 'arsalanjamal002/student-sleep-patterns',
        'folder': 'student-sleep-patterns'
    },
    {
        'name': '学生评分数据集',
        'kaggle_id': 'mahmoudelhemaly/students-grading-dataset',
        'folder': 'students-grading-dataset'
    },
    {
        'name': '学生表现数据集',
        'kaggle_id': 'rabieelkharoua/students-performance-dataset',
        'folder': 'students-performance-dataset'
    },
    {
        'name': '学生健康和出勤数据',
        'kaggle_id': 'ziya07/student-health-and-attendance-data',
        'folder': 'student-health-and-attendance-data'
    },
    {
        'name': '学生生活方式数据集',
        'kaggle_id': 'steve1215rogg/student-lifestyle-dataset',
        'folder': 'student-lifestyle-dataset'
    },
    {
        'name': '学生习惯和学术表现数据集',
        'kaggle_id': 'aryan208/student-habits-and-academic-performance-dataset',
        'folder': 'student-habits-and-academic-performance-dataset'
    }
]

def check_kaggle_config():
    """检查Kaggle API配置"""
    try:
        result = subprocess.run(['kaggle', '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✅ Kaggle CLI版本: {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError:
        print("❌ Kaggle CLI未正确配置")
        return False
    except FileNotFoundError:
        print("❌ 未找到Kaggle CLI，请先安装: pip install kaggle")
        return False

def download_dataset(dataset_info):
    """下载单个数据集"""
    name = dataset_info['name']
    kaggle_id = dataset_info['kaggle_id']
    folder = dataset_info['folder']
    
    print(f"\n📁 开始下载: {name}")
    print(f"   Kaggle ID: {kaggle_id}")
    print(f"   目标文件夹: {folder}")
    
    # 确保目标文件夹存在
    folder_path = Path(folder)
    folder_path.mkdir(exist_ok=True)
    
    try:
        # 切换到目标文件夹
        os.chdir(folder_path)
        
        # 执行下载命令
        cmd = ['kaggle', 'datasets', 'download', '-d', kaggle_id, '--unzip']
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        
        print(f"✅ {name} 下载成功")
        
        # 返回上级目录
        os.chdir('..')
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ {name} 下载失败")
        print(f"   错误信息: {e.stderr}")
        
        # 返回上级目录
        os.chdir('..')
        
        return False

def list_downloaded_files():
    """列出已下载的文件"""
    print("\n" + "="*50)
    print("📋 下载结果汇总:")
    print("="*50)
    
    for dataset in DATASETS:
        folder = dataset['folder']
        name = dataset['name']
        
        if os.path.exists(folder):
            files = list(Path(folder).glob('*.csv')) + list(Path(folder).glob('*.xlsx'))
            if files:
                print(f"✅ {name}:")
                for file in files:
                    if not file.name.endswith('_sample.csv'):  # 排除示例文件
                        size = file.stat().st_size / (1024*1024)  # MB
                        print(f"   - {file.name} ({size:.1f} MB)")
            else:
                print(f"⚠️  {name}: 未找到数据文件")
        else:
            print(f"❌ {name}: 文件夹不存在")

def main():
    """主函数"""
    print("🚀 Kaggle学生数据集批量下载工具")
    print("="*50)
    
    # 检查Kaggle配置
    if not check_kaggle_config():
        print("\n❌ 请先配置Kaggle API:")
        print("1. 访问 https://www.kaggle.com/account")
        print("2. 下载 kaggle.json 文件")
        print("3. 将文件放置到 ~/.kaggle/kaggle.json")
        print("4. 运行: chmod 600 ~/.kaggle/kaggle.json (Linux/Mac)")
        return
    
    # 确认下载
    print(f"\n📦 准备下载 {len(DATASETS)} 个数据集:")
    for dataset in DATASETS:
        print(f"   - {dataset['name']}")
    
    response = input("\n是否继续下载? (y/N): ").strip().lower()
    if response not in ['y', 'yes', '是']:
        print("❌ 下载已取消")
        return
    
    # 批量下载
    success_count = 0
    failed_count = 0
    
    for dataset in DATASETS:
        if download_dataset(dataset):
            success_count += 1
        else:
            failed_count += 1
    
    # 显示结果
    print("\n" + "="*50)
    print("🎉 批量下载完成!")
    print(f"✅ 成功: {success_count} 个")
    print(f"❌ 失败: {failed_count} 个")
    
    if success_count > 0:
        list_downloaded_files()
    
    print("\n💡 提示:")
    print("- 下载的数据文件位于各自的文件夹中")
    print("- 每个文件夹都有对应的README.md介绍文档")
    print("- 如有下载失败，可单独重试或检查网络连接")

if __name__ == "__main__":
    main()