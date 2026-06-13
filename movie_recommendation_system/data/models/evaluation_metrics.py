import pandas as pd
import numpy as np
from sklearn.metrics import mean_squared_error
import warnings
warnings.filterwarnings('ignore')


class RecommendationEvaluator:
    """
    推荐系统评估器
    支持多种评估指标：RMSE、NDCG@K、Recall@K、Precision@K
    """
    
    def __init__(self):
        pass
    
    def rmse(self, y_true, y_pred):
        """
        计算RMSE（均方根误差）
        
        Args:
            y_true: 真实评分
            y_pred: 预测评分
            
        Returns:
            float: RMSE值
        """
        if len(y_true) == 0 or len(y_pred) == 0:
            return 0.0
        return np.sqrt(mean_squared_error(y_true, y_pred))
    
    def dcg_at_k(self, relevances, k):
        """
        计算DCG@K（折损累积增益）
        
        Args:
            relevances: 相关性列表（已排序）
            k: 考虑的前k个物品
            
        Returns:
            float: DCG@K值
        """
        if k <= 0 or len(relevances) == 0:
            return 0.0
            
        k = min(k, len(relevances))
        dcg = relevances[0]  # 第一个物品的增益不需要折损
        
        for i in range(1, k):
            dcg += relevances[i] / np.log2(i + 1 + 1)  # i+1是因为索引从0开始
            
        return dcg
    
    def ndcg_at_k(self, recommended_items, relevant_items, k=10):
        """
        计算NDCG@K（归一化折损累积增益）
        
        Args:
            recommended_items: 推荐的物品列表（按推荐顺序）
            relevant_items: 相关的物品集合
            k: 考虑的前k个物品
            
        Returns:
            float: NDCG@K值（0-1之间）
        """
        if k <= 0 or len(recommended_items) == 0:
            return 0.0
            
        # 构建相关性列表
        relevances = []
        for item in recommended_items[:k]:
            if item in relevant_items:
                # 假设相关物品的评分为4或5分（高评分）
                relevances.append(1.0)
            else:
                relevances.append(0.0)
        
        # 计算DCG@K
        dcg = self.dcg_at_k(relevances, k)
        
        # 计算理想DCG@K（IDCG@K）
        ideal_relevances = sorted(relevances, reverse=True)
        idcg = self.dcg_at_k(ideal_relevances, k)
        
        if idcg == 0:
            return 0.0
            
        return dcg / idcg
    
    def recall_at_k(self, recommended_items, relevant_items, k=10):
        """
        计算Recall@K（召回率）
        
        Args:
            recommended_items: 推荐的物品列表（按推荐顺序）
            relevant_items: 相关的物品集合
            k: 考虑的前k个物品
            
        Returns:
            float: Recall@K值（0-1之间）
        """
        if len(relevant_items) == 0 or k <= 0:
            return 0.0
            
        recommended_k = set(recommended_items[:k])
        relevant_set = set(relevant_items)
        
        # 计算推荐列表中相关物品的数量
        hit_count = len(recommended_k & relevant_set)
        
        return hit_count / len(relevant_set)
    
    def precision_at_k(self, recommended_items, relevant_items, k=10):
        """
        计算Precision@K（精确率）
        
        Args:
            recommended_items: 推荐的物品列表（按推荐顺序）
            relevant_items: 相关的物品集合
            k: 考虑的前k个物品
            
        Returns:
            float: Precision@K值（0-1之间）
        """
        if k <= 0 or len(recommended_items) == 0:
            return 0.0
            
        recommended_k = set(recommended_items[:k])
        relevant_set = set(relevant_items)
        
        # 计算推荐列表中相关物品的数量
        hit_count = len(recommended_k & relevant_set)
        
        return hit_count / k
    
    def evaluate_rating_prediction(self, model, test_df):
        """
        评估评分预测性能
        
        Args:
            model: 推荐模型（需要有predict_rating方法）
            test_df: 测试数据DataFrame
            
        Returns:
            dict: 包含RMSE等指标的评估结果
        """
        print("评估评分预测性能...")
        
        y_true = []
        y_pred = []
        failed_predictions = 0
        
        for _, row in test_df.iterrows():
            user_id = row['userId']
            movie_id = row['movieId']
            true_rating = row['rating']
            
            try:
                pred_rating = model.predict_rating(user_id, movie_id)
                y_true.append(true_rating)
                y_pred.append(pred_rating)
            except Exception as e:
                failed_predictions += 1
                # 使用默认评分作为预测
                y_true.append(true_rating)
                y_pred.append(3.5)  # 默认评分
                continue
        
        # 计算RMSE
        rmse_score = self.rmse(y_true, y_pred)
        
        # 计算MAE
        mae_score = np.mean(np.abs(np.array(y_true) - np.array(y_pred)))
        
        results = {
            'rmse': rmse_score,
            'mae': mae_score,
            'n_predictions': len(y_true),
            'failed_predictions': failed_predictions
        }
        
        print(f"评分预测评估完成:")
        print(f"  RMSE: {rmse_score:.4f}")
        print(f"  MAE: {mae_score:.4f}")
        print(f"  预测数量: {len(y_true)}")
        print(f"  失败预测: {failed_predictions}")
        
        return results
    
    def evaluate_top_n_recommendation(self, model, test_df, train_df=None, k=10, n_recommendations=10):
        """
        评估Top-N推荐性能
        
        Args:
            model: 推荐模型（需要有recommend方法）
            test_df: 测试数据DataFrame
            train_df: 训练数据DataFrame（用于排除已评分物品）
            k: 评估指标中的K值
            n_recommendations: 推荐列表长度
            
        Returns:
            dict: 包含NDCG@K、Recall@K、Precision@K的评估结果
        """
        print(f"评估Top-{n_recommendations}推荐性能 (K={k})...")
        
        # 获取每个用户的测试数据
        user_test_items = {}
        for _, row in test_df.iterrows():
            user_id = row['userId']
            movie_id = row['movieId']
            rating = row['rating']
            
            if user_id not in user_test_items:
                user_test_items[user_id] = []
            
            # 只考虑高评分（>=4分）作为相关物品
            if rating >= 4.0:
                user_test_items[user_id].append(movie_id)
        
        # 获取训练数据中的用户物品交互（用于排除）
        user_train_items = {}
        if train_df is not None:
            for _, row in train_df.iterrows():
                user_id = row['userId']
                movie_id = row['movieId']
                
                if user_id not in user_train_items:
                    user_train_items[user_id] = set()
                user_train_items[user_id].add(movie_id)
        
        ndcg_scores = []
        recall_scores = []
        precision_scores = []
        evaluated_users = []
        failed_recommendations = 0
        
        for user_id, relevant_items in user_test_items.items():
            if len(relevant_items) == 0:
                continue
                
            try:
                # 获取推荐列表
                recommended_items = model.recommend(user_id, n_recommendations, exclude_rated=True)
                
                # 计算各项指标
                ndcg = self.ndcg_at_k(recommended_items, relevant_items, k)
                recall = self.recall_at_k(recommended_items, relevant_items, k)
                precision = self.precision_at_k(recommended_items, relevant_items, k)
                
                ndcg_scores.append(ndcg)
                recall_scores.append(recall)
                precision_scores.append(precision)
                evaluated_users.append(user_id)
                
            except Exception as e:
                failed_recommendations += 1
                # 使用默认分数
                ndcg_scores.append(0.0)
                recall_scores.append(0.0)
                precision_scores.append(0.0)
                continue
        
        # 计算平均值
        avg_ndcg = np.mean(ndcg_scores) if ndcg_scores else 0.0
        avg_recall = np.mean(recall_scores) if recall_scores else 0.0
        avg_precision = np.mean(precision_scores) if precision_scores else 0.0
        
        results = {
            'ndcg_at_k': avg_ndcg,
            'recall_at_k': avg_recall,
            'precision_at_k': avg_precision,
            'n_evaluated_users': len(evaluated_users),
            'failed_recommendations': failed_recommendations
        }
        
        print(f"Top-N推荐评估完成:")
        print(f"  NDCG@{k}: {avg_ndcg:.4f}")
        print(f"  Recall@{k}: {avg_recall:.4f}")
        print(f"  Precision@{k}: {avg_precision:.4f}")
        print(f"  评估用户数: {len(evaluated_users)}")
        print(f"  失败推荐: {failed_recommendations}")
        
        return results
    
    def comprehensive_evaluation(self, model, train_df, test_df, k_values=[10]):
        """
        综合评估模型性能
        
        Args:
            model: 推荐模型
            train_df: 训练数据DataFrame
            test_df: 测试数据DataFrame
            k_values: 要评估的K值列表
            
        Returns:
            dict: 综合评估结果
        """
        print("=" * 50)
        print("开始综合评估...")
        print("=" * 50)
        
        results = {}
        
        # 1. 评分预测评估
        print("\n1. 评分预测评估")
        print("-" * 30)
        rating_results = self.evaluate_rating_prediction(model, test_df)
        results['rating_prediction'] = rating_results
        
        # 2. Top-N推荐评估
        print("\n2. Top-N推荐评估")
        print("-" * 30)
        top_n_results = {}
        
        for k in k_values:
            print(f"\n评估 K={k}")
            top_n_result = self.evaluate_top_n_recommendation(
                model, test_df, train_df, k=k, n_recommendations=k
            )
            top_n_results[f'k_{k}'] = top_n_result
        
        results['top_n_recommendation'] = top_n_results
        
        # 3. 汇总结果
        print("\n" + "=" * 50)
        print("综合评估结果汇总")
        print("=" * 50)
        
        print(f"评分预测:")
        print(f"  RMSE: {rating_results['rmse']:.4f}")
        print(f"  MAE: {rating_results['mae']:.4f}")
        print(f"  预测数量: {rating_results['n_predictions']}")
        print(f"  失败预测: {rating_results['failed_predictions']}")
        
        print(f"\nTop-N推荐:")
        for k in k_values:
            k_results = top_n_results[f'k_{k}']
            print(f"  K={k}:")
            print(f"    NDCG@{k}: {k_results['ndcg_at_k']:.4f}")
            print(f"    Recall@{k}: {k_results['recall_at_k']:.4f}")
            print(f"    Precision@{k}: {k_results['precision_at_k']:.4f}")
            print(f"    评估用户数: {k_results['n_evaluated_users']}")
        
        return results


# 测试代码
if __name__ == "__main__":
    # 创建评估器
    evaluator = RecommendationEvaluator()
    
    # 测试评估指标
    print("测试评估指标...")
    
    # 测试NDCG
    recommended = [1, 2, 3, 4, 5]
    relevant = [1, 3, 5]
    ndcg = evaluator.ndcg_at_k(recommended, relevant, k=5)
    print(f"NDCG@5: {ndcg:.4f}")
    
    # 测试Recall
    recall = evaluator.recall_at_k(recommended, relevant, k=5)
    print(f"Recall@5: {recall:.4f}")
    
    # 测试Precision
    precision = evaluator.precision_at_k(recommended, relevant, k=5)
    print(f"Precision@5: {precision:.4f}")
    
    # 测试RMSE
    y_true = [3.0, 4.0, 5.0, 2.0, 1.0]
    y_pred = [3.1, 3.8, 4.5, 2.2, 0.8]
    rmse = evaluator.rmse(y_true, y_pred)
    print(f"RMSE: {rmse:.4f}")
    
    print("\n评估指标测试完成！")