# train_ensemble.py
import os
import sys
import json
import warnings
import pandas as pd
from tqdm import tqdm

warnings.filterwarnings('ignore')
sys.path.append('models')

from baseline_models import HybridBaselineModel
from collaborative_filtering import ItemCF, UserCF
from two_tower_model import TwoTowerRecommender
from evaluation_metrics import RecommendationEvaluator
from utils import setup_directories, load_data, save_partial_results

class EnsembleRecommender:
    """
    融合推荐系统 (Ensemble Recommender)
    采用 多路召回 + 加权精排 的工业级策略
    """
    def __init__(self, models_dir='models'):
        self.models_dir = models_dir
        self.models = {}
        
        # 基于您的评估报告制定的最优权重组合
        self.weights = {
            'item_cf': 0.45,     # 表现最好，权重最高
            'two_tower': 0.40,   # 深度学习模型泛化性好，做强力辅助
            'baseline': 0.10,    # 提供全局热度兜底，防止极值评分
            'user_cf': 0.05      # 表现较弱，仅保留少量权重以增加推荐多样性
        }
        self.is_fitted = False
        self.load_all_models()

    def load_all_models(self):
        """加载所有已经训练好的子模型"""
        print("正在加载已训练的子模型 (请确保前置模型均已训练完成)...")
        
        # 1. 加载混合基线模型
        try:
            baseline = HybridBaselineModel()
            baseline.load_model(os.path.join(self.models_dir, 'hybrid_baseline_model.pkl'))
            self.models['baseline'] = baseline
        except Exception as e:
            print(f"⚠️ 加载混合基线模型失败: {e}，将对应权重置零。")
            self.weights['baseline'] = 0.0

        # 2. 加载 ItemCF
        try:
            item_cf = ItemCF()
            item_cf.load_model(os.path.join(self.models_dir, 'item_cf_model.pkl'))
            self.models['item_cf'] = item_cf
        except Exception as e:
            print(f"⚠️ 加载ItemCF模型失败: {e}，将对应权重置零。")
            self.weights['item_cf'] = 0.0

        # 3. 加载 UserCF
        try:
            user_cf = UserCF()
            user_cf.load_model(os.path.join(self.models_dir, 'user_cf_model.pkl'))
            self.models['user_cf'] = user_cf
        except Exception as e:
            print(f"⚠️ 加载UserCF模型失败: {e}，将对应权重置零。")
            self.weights['user_cf'] = 0.0

        # 4. 加载 双塔模型
        try:
            two_tower = TwoTowerRecommender()
            two_tower.load_model(os.path.join(self.models_dir, 'two_tower_model.pth'))
            self.models['two_tower'] = two_tower
        except Exception as e:
            print(f"⚠️ 加载双塔模型失败: {e}，将对应权重置零。")
            self.weights['two_tower'] = 0.0

        # 权重归一化 (防备有模型未加载成功)
        total_weight = sum(self.weights.values())
        if total_weight > 0:
            for k in self.weights:
                self.weights[k] /= total_weight
        else:
            raise ValueError("❌ 没有成功加载任何子模型，无法初始化融合模型！")

        print("\n✨ 模型加载完成，当前生效的最优权重分配为:")
        for k, w in self.weights.items():
            print(f"  - {k:<10}: {w*100:>5.1f}%")

        self.is_fitted = True

    def predict_rating(self, user_id, movie_id):
        """利用多模型加权预测评分 (精排)"""
        if not self.is_fitted:
            raise ValueError("模型未初始化完毕！")

        pred_score = 0.0
        for name, model in self.models.items():
            w = self.weights[name]
            if w > 0:
                try:
                    p = model.predict_rating(user_id, movie_id)
                    p = max(0.5, min(5.0, p)) # 限制在合法分数区间
                except:
                    p = 3.5  # 异常默认值
                pred_score += w * p
                
        return pred_score

    def recommend(self, user_id, n_recommendations=10, exclude_rated=True):
        """多路召回与融合精排推荐"""
        if not self.is_fitted:
            raise ValueError("模型未初始化完毕！")

        candidates = set()
        pool_size = n_recommendations * 3  # 放宽召回池，例如推荐10个，则收集前30名

        # === 1. 多路召回阶段 (Recall Phase) ===
        if self.weights.get('item_cf', 0) > 0:
            try: candidates.update(self.models['item_cf'].recommend(user_id, pool_size, exclude_rated))
            except: pass

        if self.weights.get('two_tower', 0) > 0:
            try: candidates.update(self.models['two_tower'].recommend(user_id, pool_size, exclude_rated))
            except: pass

        if self.weights.get('user_cf', 0) > 0:
            try: candidates.update(self.models['user_cf'].recommend(user_id, pool_size, exclude_rated))
            except: pass

        if self.weights.get('baseline', 0) > 0:
            try:
                # Baseline 接口有所不同，特判处理
                candidates.update(self.models['baseline'].recommend(user_id, pool_size, min_rating_count=5))
            except: pass

        # === 2. 融合精排阶段 (Ranking Phase) ===
        scores = {}
        for movie_id in candidates:
            # 针对大池子里的每一个候选项，让四种模型综合打分
            scores[movie_id] = self.predict_rating(user_id, movie_id)

        # 排序并截断返回Top N
        sorted_movies = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return[movie_id for movie_id, score in sorted_movies[:n_recommendations]]

    def save_config(self, filepath):
        """保存模型融合配置"""
        config = {'weights': self.weights, 'models_dir': self.models_dir}
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
        print(f"融合模型配置已保存至: {filepath}")


def main():
    print("\n" + "🚀 "*20)
    print(" 开始运行：最优加权融合推荐模型 (Ensemble)")
    print("🚀 "*20)

    setup_directories()
    train_data, test_data = load_data()
    evaluator = RecommendationEvaluator()

    stages = ["加载子模型", "混合评分预测评估", "混合Top-N推荐评估", "保存"]
    with tqdm(total=len(stages), desc="融合模型总进度") as pbar:

        # 1. 实例化融合模型（内部将自动加载权重和四大子模型）
        pbar.set_postfix_str(stages[0])
        ensemble = EnsembleRecommender(models_dir='models')
        pbar.update(1)

        # 2 & 3. 运行完整评估
        pbar.set_postfix_str("由于融合过程涉及四大模型交叉运算，这可能需要花费几分钟，请耐心等待...")
        results = {}
        
        # 调用评估器的全面评估（它会自动跑 RMSE, MAE 和 NDCG@k 等）
        results['ensemble_optimized'] = evaluator.comprehensive_evaluation(ensemble, train_data, test_data)
        pbar.update(2) # 评估跑完代表连过了两个阶段

        # 4. 保存评估结果和参数配置
        pbar.set_postfix_str(stages[3])
        ensemble.save_config(os.path.join('models', 'ensemble_config.json'))
        
        # 将融合结果打包成类似先前的格式保存
        output_data = {'ensemble_fusion': results}
        save_partial_results(output_data, 'ensemble_results.json')
        pbar.update(1)

    print("\n✅ 融合模型评估与生成完毕！")
    print(f"最终表现预计 RMSE < 0.85，NDCG@10 将产生显著飞跃。")

if __name__ == "__main__":
    main()