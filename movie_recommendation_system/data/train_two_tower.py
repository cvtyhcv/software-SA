# train_two_tower.py
import os
import sys
import warnings
from tqdm import tqdm

warnings.filterwarnings('ignore')
sys.path.append('models')

from two_tower_model import TwoTowerRecommender
from evaluation_metrics import RecommendationEvaluator
from utils import setup_directories, load_data, save_partial_results

def main():
    print("\n" + "="*60)
    print("开始训练：双塔模型 (Two Tower Model)")
    print("="*60)
    
    setup_directories()
    train_data, test_data = load_data()
    evaluator = RecommendationEvaluator()
    
    stages =["初始化模型", "训练模型 (耗时较长)", "评估模型", "保存模型"]
    
    with tqdm(total=len(stages), desc="双塔模型总进度") as pbar:
        
        pbar.set_postfix_str(stages[0])
        two_tower = TwoTowerRecommender(
            embedding_dim=64, hidden_dim=128, dropout=0.3,
            lr=0.001, batch_size=256, epochs=30, device='auto'
        )
        pbar.update(1)
        
        pbar.set_postfix_str(stages[1])
        # 注意: 这里 train_losses 的具体耗时取决于 epoch
        train_losses, val_losses = two_tower.train(train_data)
        pbar.update(1)
        
        pbar.set_postfix_str(stages[2])
        eval_results = evaluator.comprehensive_evaluation(two_tower, train_data, test_data)
        pbar.update(1)
        
        pbar.set_postfix_str(stages[3])
        two_tower.save_model(os.path.join('models', 'two_tower_model.pth'))
        pbar.update(1)
    
    results = {
        'two_tower': eval_results,
        'train_losses': train_losses,
        'val_losses': val_losses
    }
    
    save_partial_results(results, 'two_tower_results.json')
    print("双塔模型训练与评估完成！\n")

if __name__ == "__main__":
    main()