# utils.py
import pandas as pd
import os
import json

def setup_directories(models_dir='models', results_dir='results'):
    """创建所需的目录"""
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(results_dir, exist_ok=True)

def load_data(data_dir='.'):
    """加载训练和测试数据"""
    print("正在加载数据...")
    train_path = os.path.join(data_dir, 'train_data.csv')
    test_path = os.path.join(data_dir, 'test_data.csv')
    
    train_data = pd.read_csv(train_path)
    test_data = pd.read_csv(test_path)
    
    print(f"训练数据: {train_data.shape}")
    print(f"测试数据: {test_data.shape}")
    return train_data, test_data

def save_partial_results(results, filename, results_dir='results'):
    """保存单个模型的评估结果"""
    filepath = os.path.join(results_dir, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"结果已保存至: {filepath}")