# train_baseline.py
import os
import sys
import warnings
from tqdm import tqdm

warnings.filterwarnings('ignore')
sys.path.append('models')

from baseline_models import BaselineModel, HybridBaselineModel
from evaluation_metrics import RecommendationEvaluator
from utils import setup_directories, load_data, save_partial_results

def main():
    print("\n" + "="*60)
    print("开始训练：基线模型 (Baseline Models)")
    print("="*60)
    
    setup_directories()
    train_data, test_data = load_data()
    evaluator = RecommendationEvaluator()
    results = {}
    
    # 使用 tqdm 建立阶段进度条
    stages =["训练简单基线模型", "评估简单基线模型", "训练混合基线模型", "评估混合基线模型", "保存模型"]
    
    with tqdm(total=len(stages), desc="基线模型总进度") as pbar:
        
        # 1. 简单基线模型
        pbar.set_postfix_str(stages[0])
        baseline_model = BaselineModel()
        baseline_model.fit(train_data)
        pbar.update(1)
        
        pbar.set_postfix_str(stages[1])
        results['baseline'] = evaluator.comprehensive_evaluation(baseline_model, train_data, test_data)
        pbar.update(1)
        
        # 2. 混合基线模型
        pbar.set_postfix_str(stages[2])
        hybrid_baseline = HybridBaselineModel(rating_weight=0.7, count_weight=0.3)
        hybrid_baseline.fit(train_data)
        pbar.update(1)
        
        pbar.set_postfix_str(stages[3])
        results['hybrid_baseline'] = evaluator.comprehensive_evaluation(hybrid_baseline, train_data, test_data)
        pbar.update(1)
        
        # 3. 保存模型
        pbar.set_postfix_str(stages[4])
        baseline_model.save_model(os.path.join('models', 'baseline_model.pkl'))
        hybrid_baseline.save_model(os.path.join('models', 'hybrid_baseline_model.pkl'))
        pbar.update(1)
        
    # 保存结果为 JSON 供最后生成报告使用
    save_partial_results(results, 'baseline_results.json')
    print("基线模型训练与评估完成！\n")

if __name__ == "__main__":
    main()