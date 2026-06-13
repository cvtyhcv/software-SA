# train_cf.py
import os
import sys
import warnings
from tqdm import tqdm

warnings.filterwarnings('ignore')
sys.path.append('models')

from collaborative_filtering import ItemCF, UserCF
from evaluation_metrics import RecommendationEvaluator
from utils import setup_directories, load_data, save_partial_results

def main():
    print("\n" + "="*60)
    print("开始训练：协同过滤模型 (Collaborative Filtering)")
    print("="*60)
    
    setup_directories()
    train_data, test_data = load_data()
    evaluator = RecommendationEvaluator()
    results = {}
    
    stages =["训练ItemCF模型", "评估ItemCF模型", "训练UserCF模型", "评估UserCF模型", "保存模型"]
    
    with tqdm(total=len(stages), desc="协同过滤总进度") as pbar:
        
        # 1. ItemCF
        pbar.set_postfix_str(stages[0])
        item_cf = ItemCF(k_neighbors=50)
        item_cf.fit(train_data)
        pbar.update(1)
        
        pbar.set_postfix_str(stages[1])
        results['item_cf'] = evaluator.comprehensive_evaluation(item_cf, train_data, test_data)
        pbar.update(1)
        
        # 2. UserCF
        pbar.set_postfix_str(stages[2])
        user_cf = UserCF(k_neighbors=50)
        user_cf.fit(train_data)
        pbar.update(1)
        
        pbar.set_postfix_str(stages[3])
        results['user_cf'] = evaluator.comprehensive_evaluation(user_cf, train_data, test_data)
        pbar.update(1)
        
        # 3. 保存
        pbar.set_postfix_str(stages[4])
        item_cf.save_model(os.path.join('models', 'item_cf_model.pkl'))
        user_cf.save_model(os.path.join('models', 'user_cf_model.pkl'))
        pbar.update(1)
        
    save_partial_results(results, 'cf_results.json')
    print("协同过滤模型训练与评估完成！\n")

if __name__ == "__main__":
    main()