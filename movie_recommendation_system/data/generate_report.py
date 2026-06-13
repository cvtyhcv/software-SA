# generate_report.py
import os
import json
from datetime import datetime
from utils import load_data

def load_partial_results(results_dir='results'):
    """读取所有单独训练输出的 json 结果文件"""
    all_results = {}
    
    file_mapping = {
        'baseline_models': 'baseline_results.json',
        'collaborative_filtering': 'cf_results.json',
        'deep_learning': 'two_tower_results.json',
        'ensemble_fusion': 'ensemble_results.json'
    }
    
    for category, filename in file_mapping.items():
        filepath = os.path.join(results_dir, filename)
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                all_results[category] = json.load(f)
        else:
            print(f"警告: 找不到 {filename}，报告中将缺失 [{category}] 的数据。请先运行对应的训练脚本。")
            
    return all_results

def create_comparison_table(all_results):
    """创建对比表格字典"""
    comparison_table = {}
    
    for category, models in all_results.items():
        category_table = {}
        for model_name, results in models.items():
            if isinstance(results, dict) and 'rating_prediction' in results and 'top_n_recommendation' in results:
                rating_results = results['rating_prediction']
                top_n_results = results['top_n_recommendation']['k_10']  # 使用k=10的结果
                
                category_table[model_name] = {
                    'rmse': rating_results['rmse'],
                    'mae': rating_results['mae'],
                    'ndcg_at_10': top_n_results['ndcg_at_k'],
                    'recall_at_10': top_n_results['recall_at_k'],
                    'precision_at_10': top_n_results['precision_at_k']
                }
        if category_table:
            comparison_table[category] = category_table
            
    return comparison_table

def main():
    print("\n" + "="*60)
    print("生成模型最终对比报告")
    print("="*60)
    
    train_data, test_data = load_data()
    all_results = load_partial_results()
    
    if not all_results:
        print("未找到任何评估结果，无法生成报告！请先运行训练脚本。")
        return

    comparison_table = create_comparison_table(all_results)
    
    report = {
        'timestamp': datetime.now().isoformat(),
        'data_info': {
            'train_samples': len(train_data),
            'test_samples': len(test_data),
            'n_users': train_data['userId'].nunique(),
            'n_movies': train_data['movieId'].nunique()
        },
        'results': all_results,
        'comparison_table': comparison_table
    }
    
    # 保存报告
    report_path = os.path.join('results', 'model_comparison_report.json')
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"\n模型对比报告已保存到: {report_path}")
    
    # 打印简化对比表
    print("\n模型性能对比:")
    print("-" * 85)
    print(f"{'模型':<20} {'RMSE':<12} {'NDCG@10':<12} {'Recall@10':<12} {'Precision@10':<12}")
    print("-" * 85)
    
    for category, models in comparison_table.items():
        for model_name, metrics in models.items():
            print(f"{model_name:<20} {metrics['rmse']:<12.4f} {metrics['ndcg_at_10']:<12.4f} "
                  f"{metrics['recall_at_10']:<12.4f} {metrics['precision_at_10']:<12.4f}")
    print("-" * 85)

if __name__ == "__main__":
    main()