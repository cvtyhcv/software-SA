import os
import sys
import json
import warnings
import pandas as pd
import numpy as np
from tqdm import tqdm
import pickle
from datetime import datetime

warnings.filterwarnings('ignore')
sys.path.append('models')

from feature_crossing_model import FeatureCrossingRecommender
from evaluation_metrics import RecommendationEvaluator
from utils import setup_directories, load_data, save_partial_results


class EnsembleWithFeatureCrossing:
    def __init__(self, models_dir='models'):
        self.models_dir = models_dir
        self.models = {}
        
        self.weights = {
            'feature_cross': 0.40,
            'item_cf': 0.35,
            'two_tower': 0.15,
            'baseline': 0.05,
            'user_cf': 0.05
        }
        
        self.is_fitted = False
        self.feature_cross_model = None
        self.item_cf = None
        self.two_tower = None
        self.baseline = None
        self.user_cf = None
        self.load_all_models()
    
    def load_all_models(self):
        print("加载所有模型...")
        
        try:
            self.feature_cross_model = FeatureCrossingRecommender()
            self.feature_cross_model.load_model(os.path.join(self.models_dir, 'feature_crossing_model.pkl'))
            print("✓ 特征交叉模型加载成功")
        except Exception as e:
            print(f"✗ 加载特征交叉模型失败: {e}")
            self.weights['feature_cross'] = 0.0
        
        try:
            from collaborative_filtering import ItemCF
            self.item_cf = ItemCF()
            self.item_cf.load_model(os.path.join(self.models_dir, 'item_cf_model.pkl'))
            print("✓ ItemCF模型加载成功")
        except Exception as e:
            print(f"✗ 加载ItemCF模型失败: {e}")
            self.weights['item_cf'] = 0.0
        
        try:
            from collaborative_filtering import UserCF
            self.user_cf = UserCF()
            self.user_cf.load_model(os.path.join(self.models_dir, 'user_cf_model.pkl'))
            print("✓ UserCF模型加载成功")
        except Exception as e:
            print(f"✗ 加载UserCF模型失败: {e}")
            self.weights['user_cf'] = 0.0
        
        try:
            from two_tower_model import TwoTowerRecommender
            self.two_tower = TwoTowerRecommender()
            self.two_tower.load_model(os.path.join(self.models_dir, 'two_tower_model.pth'))
            print("✓ 双塔模型加载成功")
        except Exception as e:
            print(f"✗ 加载双塔模型失败: {e}")
            self.weights['two_tower'] = 0.0
        
        try:
            from baseline_models import HybridBaselineModel
            self.baseline = HybridBaselineModel()
            self.baseline.load_model(os.path.join(self.models_dir, 'hybrid_baseline_model.pkl'))
            print("✓ 混合基线模型加载成功")
        except Exception as e:
            print(f"✗ 加载混合基线模型失败: {e}")
            self.weights['baseline'] = 0.0
        
        total_weight = sum(self.weights.values())
        if total_weight > 0:
            for k in self.weights:
                self.weights[k] /= total_weight
        else:
            raise ValueError("没有成功加载任何模型！")
        
        print("\n模型权重分配:")
        for k, w in self.weights.items():
            print(f"  - {k:<15}: {w*100:>5.1f}%")
        
        self.is_fitted = True
    
    def predict_rating(self, user_id, movie_id):
        if not self.is_fitted:
            raise ValueError("模型未初始化完毕！")
        
        pred_score = 0.0
        
        if self.weights.get('feature_cross', 0) > 0 and self.feature_cross_model is not None:
            try:
                p = self.feature_cross_model.predict_rating(user_id, movie_id)
                p = max(0.5, min(5.0, p))
                pred_score += self.weights['feature_cross'] * p
            except:
                pred_score += self.weights['feature_cross'] * 3.5
        
        if self.weights.get('item_cf', 0) > 0 and self.item_cf is not None:
            try:
                p = self.item_cf.predict_rating(user_id, movie_id)
                p = max(0.5, min(5.0, p))
                pred_score += self.weights['item_cf'] * p
            except:
                pred_score += self.weights['item_cf'] * 3.5
        
        if self.weights.get('two_tower', 0) > 0 and self.two_tower is not None:
            try:
                p = self.two_tower.predict_rating(user_id, movie_id)
                p = max(0.5, min(5.0, p))
                pred_score += self.weights['two_tower'] * p
            except:
                pred_score += self.weights['two_tower'] * 3.5
        
        if self.weights.get('user_cf', 0) > 0 and self.user_cf is not None:
            try:
                p = self.user_cf.predict_rating(user_id, movie_id)
                p = max(0.5, min(5.0, p))
                pred_score += self.weights['user_cf'] * p
            except:
                pred_score += self.weights['user_cf'] * 3.5
        
        if self.weights.get('baseline', 0) > 0 and self.baseline is not None:
            try:
                p = self.baseline.predict_rating(user_id, movie_id)
                p = max(0.5, min(5.0, p))
                pred_score += self.weights['baseline'] * p
            except:
                pred_score += self.weights['baseline'] * 3.5
        
        return pred_score
    
    def recommend(self, user_id, n_recommendations=10, exclude_rated=True):
        if not self.is_fitted:
            raise ValueError("模型未初始化完毕！")
        
        candidates = set()
        pool_size = n_recommendations * 3
        
        if self.weights.get('item_cf', 0) > 0 and self.item_cf is not None:
            try:
                candidates.update(self.item_cf.recommend(user_id, pool_size, exclude_rated))
            except:
                pass
        
        if self.weights.get('two_tower', 0) > 0 and self.two_tower is not None:
            try:
                candidates.update(self.two_tower.recommend(user_id, pool_size, exclude_rated))
            except:
                pass
        
        if self.weights.get('user_cf', 0) > 0 and self.user_cf is not None:
            try:
                candidates.update(self.user_cf.recommend(user_id, pool_size, exclude_rated))
            except:
                pass
        
        if self.weights.get('baseline', 0) > 0 and self.baseline is not None:
            try:
                candidates.update(self.baseline.recommend(user_id, pool_size, min_rating_count=5))
            except:
                pass
        
        scores = {}
        for movie_id in candidates:
            scores[movie_id] = self.predict_rating(user_id, movie_id)
        
        sorted_movies = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [movie_id for movie_id, score in sorted_movies[:n_recommendations]]
    
    def save_config(self, filepath):
        config = {
            'weights': self.weights,
            'models_dir': self.models_dir,
            'created_at': datetime.now().isoformat()
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        print(f"增强融合模型配置已保存至: {filepath}")


def print_feature_crossing_summary():
    print("\n" + "=" * 70)
    print(" 特征交叉特征列表")
    print("=" * 70)
    
    crossed_features = [
        "1. 用户-电影统计交叉特征",
        "   - user_movie_avg_product: 用户平均评分 × 电影平均评分",
        "   - user_movie_rating_diff: 用户平均评分 - 电影平均评分",
        "   - user_movie_rating_ratio: 用户平均评分 / 电影平均评分",
        "   - user_movie_count_product: 用户评分次数 × 电影被评分次数",
        "",
        "2. 用户-类型偏好交叉特征",
        "   - user_pref_genre_*: 用户对各类型的偏好评分",
        "   - 包含所有 {n_genres} 个类型的用户偏好特征",
        "",
        "3. 类型共现交叉特征",
        "   - genre_pair_*: 类型对共现特征 (最多10对)",
        "   - 捕捉不同类型电影的组合关系",
        "",
        "4. 时间-行为交叉特征",
        "   - time_user_activity: 时间段 × 用户活跃度",
        "   - time_movie_popularity: 时间段 × 电影热门度",
        "   - weekend_user_activity: 周末标志 × 用户活跃度",
        "",
        "5. 流行度交叉特征",
        "   - user_movie_popularity: 用户活跃度 × 电影热门度",
        "   - popularity_score: 电影热门度得分",
        "   - user_activity_score: 用户活跃度得分",
    ]
    
    for line in crossed_features:
        print(line)
    
    print("\n总共生成 20+ 个特征交叉特征")


def main():
    print("\n" + "🌟" * 30)
    print(" 特征交叉推荐模型 - 训练、评估与对比")
    print("🌟" * 30)
    
    setup_directories()
    train_data, test_data = load_data()
    movies_df = pd.read_csv('ml-latest-small/movies.csv')
    evaluator = RecommendationEvaluator()
    
    print("\n" + "=" * 70)
    print(" 第一步：训练特征交叉模型")
    print("=" * 70)
    
    model = FeatureCrossingRecommender(
        embedding_dim=32,
        hidden_dims=[128, 64],
        dropout=0.3,
        lr=0.001,
        batch_size=256,
        epochs=50,
        device='auto'
    )
    
    train_losses, val_losses = model.train(train_data, test_data, movies_df)
    model.save_model('models/feature_crossing_model.pkl')
    
    print_feature_crossing_summary()
    
    print("\n" + "=" * 70)
    print(" 第二步：评估特征交叉模型")
    print("=" * 70)
    
    print("\n准备测试数据...")
    test_features, test_labels = model.prepare_data(test_data, movies_df)
    test_features_scaled = model.scaler.transform(test_features)
    
    import torch
    model.model.eval()
    y_true = []
    y_pred = []
    
    with torch.no_grad():
        batch_size = 256
        for i in range(0, len(test_features_scaled), batch_size):
            batch_features = test_features_scaled[i:i+batch_size]
            batch_tensor = torch.FloatTensor(batch_features).to(model.device)
            predictions = model.model(batch_tensor).cpu().numpy()
            y_pred.extend(predictions)
            y_true.extend(test_labels[i:i+batch_size])
    
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    y_pred = np.clip(y_pred, 0.5, 5.0)
    
    fc_rmse = evaluator.rmse(y_true, y_pred)
    fc_mae = np.mean(np.abs(y_true - y_pred))
    
    print(f"\n特征交叉模型评分预测结果:")
    print(f"  RMSE: {fc_rmse:.4f}")
    print(f"  MAE: {fc_mae:.4f}")
    
    print("\n" + "=" * 70)
    print(" 第三步：训练增强融合模型（特征交叉 + 其他模型）")
    print("=" * 70)
    
    print("\n加载已训练的特征交叉模型并构建增强融合模型...")
    ensemble_fc = EnsembleWithFeatureCrossing(models_dir='models')
    
    print("\n" + "=" * 70)
    print(" 第四步：评估增强融合模型")
    print("=" * 70)
    
    print("\n评估增强融合模型的评分预测...")
    results = evaluator.comprehensive_evaluation(ensemble_fc, train_data, test_data, k_values=[10])
    
    print("\n" + "=" * 70)
    print(" 第五步：对比原始集成模型")
    print("=" * 70)
    
    try:
        from train_ensemble import EnsembleRecommender
        original_ensemble = EnsembleRecommender(models_dir='models')
        print("\n加载原始集成模型成功，开始评估...")
        
        original_results = evaluator.comprehensive_evaluation(original_ensemble, train_data, test_data, k_values=[10])
        
        print("\n" + "=" * 70)
        print(" 模型性能对比报告")
        print("=" * 70)
        
        print("\n【评分预测性能对比】")
        print("-" * 70)
        print(f"{'模型':<30} {'RMSE':<15} {'MAE':<15} {'提升':<15}")
        print("-" * 70)
        
        fc_result = results['rating_prediction']
        orig_result = original_results['rating_prediction']
        
        fc_rmse_display = fc_result['rmse']
        orig_rmse = orig_result['rmse']
        rmse_improvement = ((orig_rmse - fc_rmse_display) / orig_rmse * 100) if orig_rmse > 0 else 0
        
        print(f"{'特征交叉模型':<30} {fc_rmse_display:<15.4f} {fc_result['mae']:<15.4f} {'-':<15}")
        print(f"{'原始集成模型':<30} {orig_rmse:<15.4f} {orig_result['mae']:<15.4f} {'-':<15}")
        
        print("\n【增强融合模型 vs 原始集成模型】")
        print("-" * 70)
        
        ensemble_rmse = fc_result['rmse']
        ensemble_mae = fc_result['mae']
        
        ensemble_ndcg = results['top_n_recommendation']['k_10']['ndcg_at_k']
        orig_ndcg = original_results['top_n_recommendation']['k_10']['ndcg_at_k']
        
        print(f"{'模型':<30} {'RMSE':<12} {'MAE':<12} {'NDCG@10':<12} {'提升':<12}")
        print("-" * 70)
        print(f"{'原始集成模型':<30} {orig_rmse:<12.4f} {orig_result['mae']:<12.4f} {orig_ndcg:<12.4f} {'-':<12}")
        print(f"{'增强融合模型':<30} {ensemble_rmse:<12.4f} {ensemble_mae:<12.4f} {ensemble_ndcg:<12.4f} {'+' if ensemble_ndcg > orig_ndcg else ''}{(ensemble_ndcg-orig_ndcg)*100:.2f}%")
        
        print("\n【详细性能指标】")
        print("-" * 70)
        
        metrics = [
            ('RMSE', orig_rmse, ensemble_rmse, '↓'),
            ('MAE', orig_result['mae'], ensemble_mae, '↓'),
            ('NDCG@10', orig_ndcg, ensemble_ndcg, '↑'),
            ('Recall@10', original_results['top_n_recommendation']['k_10']['recall_at_k'],
             results['top_n_recommendation']['k_10']['recall_at_k'], '↑'),
            ('Precision@10', original_results['top_n_recommendation']['k_10']['precision_at_k'],
             results['top_n_recommendation']['k_10']['precision_at_k'], '↑')
        ]
        
        print(f"{'指标':<20} {'原始集成模型':<20} {'增强融合模型':<20} {'变化':<10}")
        print("-" * 70)
        
        for metric_name, orig_val, ens_val, direction in metrics:
            if direction == '↓':
                improvement = ((orig_val - ens_val) / orig_val * 100) if orig_val > 0 else 0
                change_str = f"{direction}{abs(improvement):.2f}%"
            else:
                improvement = ((ens_val - orig_val) / orig_val * 100) if orig_val > 0 else 0
                change_str = f"{direction}{abs(improvement):.2f}%"
            
            print(f"{metric_name:<20} {orig_val:<20.4f} {ens_val:<20.4f} {change_str:<10}")
        
        print("\n【结论】")
        print("-" * 70)
        
        if ensemble_rmse < orig_rmse:
            print(f"✓ 增强融合模型在RMSE上提升了 {((orig_rmse-ensemble_rmse)/orig_rmse*100):.2f}%")
        else:
            print(f"✗ 增强融合模型在RMSE上下降了 {((ensemble_rmse-orig_rmse)/orig_rmse*100):.2f}%")
        
        if ensemble_ndcg > orig_ndcg:
            print(f"✓ 增强融合模型在NDCG@10上提升了 {((ensemble_ndcg-orig_ndcg)/orig_ndcg*100):.2f}%")
        else:
            print(f"✗ 增强融合模型在NDCG@10上下降了 {((orig_ndcg-ensemble_ndcg)/orig_ndcg*100):.2f}%")
        
        print("\n特征交叉特征说明：")
        print("=" * 70)
        print("1. 用户-电影统计交叉特征：捕捉用户评分习惯与电影质量的交互")
        print("2. 用户-类型偏好交叉特征：学习用户对不同电影类型的偏好模式")
        print("3. 类型共现交叉特征：发现类型组合的协同效应")
        print("4. 时间-行为交叉特征：捕捉时间因素对用户行为的影响")
        print("5. 流行度交叉特征：建模热门程度与用户活跃度的关系")
        print("=" * 70)
        
    except Exception as e:
        print(f"加载原始集成模型失败: {e}")
        print("将仅保存特征交叉模型的结果...")
    
    print("\n保存评估结果...")
    save_partial_results(results, 'feature_crossing_comparison_results.json')
    ensemble_fc.save_config(os.path.join('models', 'ensemble_with_fc_config.json'))
    
    print("\n" + "=" * 70)
    print("✅ 特征交叉模型训练、评估与对比完成！")
    print("=" * 70)
    
    print("\n生成的文件:")
    print("  - models/feature_crossing_model.pkl: 特征交叉模型")
    print("  - models/ensemble_with_fc_config.json: 增强融合模型配置")
    print("  - results/feature_crossing_comparison_results.json: 对比评估结果")
    print("  - results/feature_crossing_results.json: 特征交叉模型单独结果")


if __name__ == "__main__":
    main()
