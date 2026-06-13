# 电影推荐系统 - 项目总结

## 项目概述
本项目是一个完整的电影推荐系统，实现了从数据探索到模型训练的全流程。

## 项目结构
```
movie_recommendation_system/
├── data/                           # 数据目录
│   ├── ml-latest-small/           # MovieLens数据集
│   │   ├── ratings.csv           # 用户评分数据
│   │   ├── movies.csv          # 电影信息数据
│   │   ├── tags.csv            # 用户标签数据
│   │   └── links.csv           # 外部链接数据
│   ├── models/                   # 模型实现
│   │   ├── baseline_models.py    # 基线模型
│   │   ├── collaborative_filtering.py  # 协同过滤
│   │   ├── two_tower_model.py    # 双塔深度学习模型
│   │   ├── evaluation_metrics.py # 评估指标
│   │   └── baseline_model.pkl    # 训练好的模型
│   ├── results/                  # 测试结果
│   │   └── quick_test_results.json
│   ├── train_data.csv           # 训练数据
│   ├── test_data.csv            # 测试数据
│   ├── data_exploration.py      # 数据探索脚本
│   ├── detailed_visualization.py # 详细可视化
│   ├── simple_analysis.py       # 简单分析
│   ├── phase1_summary.md        # 第一阶段总结
│   └── phase2_summary.md        # 第二阶段总结
├── backend/                      # 后端代码
│   ├── requirements.txt         # 后端依赖
│   └── ...
├── frontend/                     # 前端代码
│   └── ...
├── requirements.txt              # 项目总依赖
└── README.md                    # 项目说明
```

## 第一阶段：数据探索与预处理

### 已完成内容
- ✅ 数据加载与基本统计
- ✅ 探索性数据分析（EDA）
- ✅ 数据可视化（分布图、热力图等）
- ✅ 数据预处理（过滤冷门数据、标签编码）
- ✅ 训练集/测试集划分（80%/20%）

### 关键发现
- 用户评分呈长尾分布
- 电影评分集中在3-4分区间
- 不同电影类型的评分分布存在差异

## 第二阶段：离线模型训练与评估

### 已实现模型

#### 1. 基线模型 (Baselines)
- **全局热门推荐模型**：基于最高平均分或最多评价次数
- **混合基线模型**：结合评分和次数的综合策略
- 支持评分预测和Top-N推荐

#### 2. 协同过滤模型
- **ItemCF**：基于物品的协同过滤
- **UserCF**：基于用户的协同过滤
- 支持相似度计算和个性化推荐

#### 3. 深度学习模型
- **双塔模型 (Two-Tower)**：
  - 用户塔和电影塔分离设计
  - 使用PyTorch实现
  - 支持端到端训练
  - 包含Embedding、全连接层、Dropout和BatchNorm

#### 4. 评估指标
- **评分预测**：RMSE、MAE
- **Top-N推荐**：NDCG@K、Recall@K、Precision@K

### 模型性能对比

| 模型 | RMSE | MAE | 特点 |
|------|------|-----|------|
| Baseline | 1.0137 | 0.7747 | 简单稳定，适合冷启动 |
| ItemCF | 1.0648 | 0.8376 | 个性化推荐，计算效率高 |

## 技术栈

### 核心依赖
```
# 数据科学
pandas==2.2.3
numpy==2.1.3
scikit-learn==1.5.2
matplotlib==3.9.2
seaborn==0.13.2

# 深度学习
torch==2.5.1
torchvision==0.20.1

# Web框架
Django==6.0.1
DjangoRESTFramework==3.15.1

# 推荐系统
scikit-surprise==0.19.7
implicit==0.7.6
```

## 使用方法

### 1. 环境安装
```bash
pip install -r requirements.txt
```

### 2. 数据探索
```bash
cd data
python data_exploration.py
python detailed_visualization.py
```

### 3. 模型测试
```bash
cd data
python quick_test.py  # 快速测试
python test_models.py  # 完整测试
```

### 4. 模型训练
```bash
cd data
python train_and_evaluate.py
```

## 项目特点

1. **完整的推荐系统流程**：从数据探索到模型部署
2. **多种算法实现**：涵盖传统机器学习到深度学习
3. **统一的评估体系**：标准化的模型评估指标
4. **模块化设计**：易于扩展和维护
5. **中文支持**：完整的中文文档和代码注释

## 后续发展方向

1. **模型优化**：超参数调优和特征工程
2. **实时推荐**：支持在线学习和增量更新
3. **多模态融合**：整合文本、图像等多模态信息
4. **冷启动优化**：改善新用户和新物品的推荐效果
5. **A/B测试**：在线评估和模型选择
6. **系统部署**：完整的生产环境部署方案

## 联系信息
如有问题或建议，欢迎联系交流。