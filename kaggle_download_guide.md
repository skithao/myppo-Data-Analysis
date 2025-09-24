# Kaggle数据集下载指南

## 概述
本指南将帮助您配置Kaggle API并下载真实的学生数据集。

## 前置准备

### 1. 注册Kaggle账号
- 访问 [Kaggle官网](https://www.kaggle.com/) 注册账号
- 完成邮箱验证

### 2. 获取API Token
1. 登录Kaggle后，点击右上角头像
2. 选择 "Account" 进入账户设置
3. 滚动到 "API" 部分
4. 点击 "Create New API Token"
5. 下载 `kaggle.json` 文件

### 3. 配置API Token
将下载的 `kaggle.json` 文件放置到以下位置：

**Windows系统：**
```
C:\Users\你的用户名\.kaggle\kaggle.json
```

**Linux/Mac系统：**
```
~/.kaggle/kaggle.json
```

### 4. 设置文件权限（Linux/Mac）
```bash
chmod 600 ~/.kaggle/kaggle.json
```

## 下载数据集

### 方法一：使用批量下载脚本
```bash
# 进入数据目录
cd s:\xxq\PPO\data

# 运行批量下载脚本
python kaggle_batch_download.py
```

### 方法二：手动下载单个数据集
```bash
# 学生睡眠模式数据集
cd student-sleep-patterns
kaggle datasets download -d arsalanjamal002/student-sleep-patterns --unzip

# 学生评分数据集
cd ../students-grading-dataset
kaggle datasets download -d mahmoudelhemaly/students-grading-dataset --unzip

# 学生表现数据集
cd ../students-performance-dataset
kaggle datasets download -d rabieelkharoua/students-performance-dataset --unzip

# 学生健康和出勤数据
cd ../student-health-and-attendance-data
kaggle datasets download -d ziya07/student-health-and-attendance-data --unzip

# 学生生活方式数据集
cd ../student-lifestyle-dataset
kaggle datasets download -d steve1215rogg/student-lifestyle-dataset --unzip

# 学生习惯和学术表现数据集
cd ../student-habits-and-academic-performance-dataset
kaggle datasets download -d aryan208/student-habits-and-academic-performance-dataset --unzip
```

## 验证下载
下载完成后，每个文件夹应包含：
- `README.md` - 数据集介绍文档
- 真实的CSV/Excel数据文件
- `*_sample.csv` - 示例数据文件（可删除）

## 常见问题

### Q: 提示 "403 Forbidden" 错误
**A:** 检查以下几点：
1. 确认kaggle.json文件路径正确
2. 确认API Token有效（可重新生成）
3. 确认网络连接正常

### Q: 提示 "Dataset not found" 错误
**A:** 
1. 检查数据集URL是否正确
2. 确认数据集是公开的
3. 尝试在Kaggle网站上手动访问数据集

### Q: 下载速度很慢
**A:**
1. 使用代理或VPN
2. 选择网络较好的时间段下载
3. 可以分批下载，避免同时下载多个大文件

## 数据使用注意事项

1. **版权声明**: 所有数据集均来自Kaggle，请遵守相应的使用许可
2. **数据质量**: 下载后建议进行数据质量检查
3. **隐私保护**: 如数据涉及个人信息，请注意隐私保护
4. **学术使用**: 如用于学术研究，请适当引用数据来源

## 技术支持
如遇到问题，可以：
1. 查看Kaggle官方文档
2. 在Kaggle社区寻求帮助
3. 检查本项目的issue页面

---
**作者**: sunsky  
**更新时间**: 2025-01-23  
**项目**: PPO学生数据分析