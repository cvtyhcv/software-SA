import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from collections import defaultdict
import pickle
import warnings
warnings.filterwarnings('ignore')

class ItemCF:
    """
    基于物品的协同过滤 (Item-based Collaborative Filtering)
    """
    
    def __init__(self, k_neighbors=50):
        """
        初始化ItemCF模型
        
        Args:
            k_neighbors: 邻居数量
        """
        self.k_neighbors = k_neighbors
        self.item_similarity = None
        self.user_item_ratings = None
        self.item_user_ratings = None
        self.global_mean = None
        self.is_fitted = False
        
    def fit(self, ratings_df):
        """
        训练ItemCF模型
        
        Args:
            ratings_df: 包含userId, movieId, rating的DataFrame
        """
        print("训练ItemCF模型...")
        
        # 计算全局平均评分
        self.global_mean = ratings_df['rating'].mean()
        
        # 构建用户-物品评分矩阵
        self.user_item_ratings = ratings_df.pivot_table(
            index='userId', columns='movieId', values='rating'
        ).fillna(0)
        
        # 构建物品-用户评分矩阵
        self.item_user_ratings = self.user_item_ratings.T
        
        # 计算物品相似度矩阵
        print("计算物品相似度矩阵...")
        self.item_similarity = cosine_similarity(self.item_user_ratings)
        
        # 将相似度矩阵转换为DataFrame
        self.item_similarity = pd.DataFrame(
            self.item_similarity,
            index=self.item_user_ratings.index,
            columns=self.item_user_ratings.index
        )
        
        self.is_fitted = True
        print("ItemCF模型训练完成！")
        print(f"物品总数: {len(self.item_similarity)}")
        print(f"用户总数: {len(self.user_item_ratings)}")
    
    def predict_rating(self, user_id, item_id):
        """
        预测用户对物品的评分
        
        Args:
            user_id: 用户ID
            item_id: 物品ID
            
        Returns:
            float: 预测的评分
        """
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        # 如果用户或物品不在训练集中，返回全局平均评分
        if user_id not in self.user_item_ratings.index or item_id not in self.item_similarity.index:
            return self.global_mean
            
        # 获取用户评分过的物品
        user_ratings = self.user_item_ratings.loc[user_id]
        rated_items = user_ratings[user_ratings > 0].index
        
        if len(rated_items) == 0:
            return self.global_mean
            
        # 计算物品相似度
        similarities = self.item_similarity.loc[item_id, rated_items]
        
        # 选择最相似的k个物品
        top_k_similar = similarities.nlargest(self.k_neighbors)
        
        # 计算预测评分
        numerator = 0
        denominator = 0
        
        for similar_item, similarity in top_k_similar.items():
            if similarity > 0:  # 只考虑正相似度
                rating = user_ratings[similar_item]
                numerator += similarity * rating
                denominator += abs(similarity)
        
        if denominator == 0:
            return self.global_mean
            
        predicted_rating = numerator / denominator
        
        # 确保评分在合理范围内
        return max(0.5, min(5.0, predicted_rating))
    
    def recommend(self, user_id, n_recommendations=10, exclude_rated=True):
        """
        为用户推荐物品
        
        Args:
            user_id: 用户ID
            n_recommendations: 推荐数量
            exclude_rated: 是否排除已评分的物品
            
        Returns:
            list: 推荐的物品ID列表
        """
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        if user_id not in self.user_item_ratings.index:
            # 新用户，返回热门物品
            popular_items = self.item_user_ratings.sum(axis=1).nlargest(n_recommendations)
            return popular_items.index.tolist()
            
        # 获取用户未评分的物品
        user_ratings = self.user_item_ratings.loc[user_id]
        
        if exclude_rated:
            unrated_items = user_ratings[user_ratings == 0].index
        else:
            unrated_items = self.item_similarity.index
            
        # 计算对所有未评分物品的预测评分
        predictions = {}
        for item in unrated_items:
            pred_rating = self.predict_rating(user_id, item)
            predictions[item] = pred_rating
            
        # 按预测评分排序，返回top N
        recommended_items = sorted(predictions.items(), key=lambda x: x[1], reverse=True)
        return [item for item, rating in recommended_items[:n_recommendations]]
    
    def save_model(self, filepath):
        """保存模型"""
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        model_data = {
            'k_neighbors': self.k_neighbors,
            'item_similarity': self.item_similarity,
            'user_item_ratings': self.user_item_ratings,
            'item_user_ratings': self.item_user_ratings,
            'global_mean': self.global_mean,
            'is_fitted': self.is_fitted
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"ItemCF模型已保存到: {filepath}")
    
    def load_model(self, filepath):
        """加载模型"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.k_neighbors = model_data['k_neighbors']
        self.item_similarity = model_data['item_similarity']
        self.user_item_ratings = model_data['user_item_ratings']
        self.item_user_ratings = model_data['item_user_ratings']
        self.global_mean = model_data['global_mean']
        self.is_fitted = model_data['is_fitted']
        
        print(f"ItemCF模型已从 {filepath} 加载")


class UserCF:
    """
    基于用户的协同过滤 (User-based Collaborative Filtering)
    """
    
    def __init__(self, k_neighbors=50):
        """
        初始化UserCF模型
        
        Args:
            k_neighbors: 邻居数量
        """
        self.k_neighbors = k_neighbors
        self.user_similarity = None
        self.user_item_ratings = None
        self.global_mean = None
        self.is_fitted = False
        
    def fit(self, ratings_df):
        """
        训练UserCF模型
        
        Args:
            ratings_df: 包含userId, movieId, rating的DataFrame
        """
        print("训练UserCF模型...")
        
        # 计算全局平均评分
        self.global_mean = ratings_df['rating'].mean()
        
        # 构建用户-物品评分矩阵
        self.user_item_ratings = ratings_df.pivot_table(
            index='userId', columns='movieId', values='rating'
        ).fillna(0)
        
        # 计算用户相似度矩阵
        print("计算用户相似度矩阵...")
        self.user_similarity = cosine_similarity(self.user_item_ratings)
        
        # 将相似度矩阵转换为DataFrame
        self.user_similarity = pd.DataFrame(
            self.user_similarity,
            index=self.user_item_ratings.index,
            columns=self.user_item_ratings.index
        )
        
        self.is_fitted = True
        print("UserCF模型训练完成！")
        print(f"用户总数: {len(self.user_similarity)}")
        print(f"物品总数: {len(self.user_item_ratings.columns)}")
    
    def predict_rating(self, user_id, item_id):
        """
        预测用户对物品的评分
        
        Args:
            user_id: 用户ID
            item_id: 物品ID
            
        Returns:
            float: 预测的评分
        """
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        # 如果用户或物品不在训练集中，返回全局平均评分
        if user_id not in self.user_similarity.index or item_id not in self.user_item_ratings.columns:
            return self.global_mean
            
        # 找到最相似的k个用户
        similar_users = self.user_similarity.loc[user_id].nlargest(self.k_neighbors + 1)[1:]  # 排除自己
        
        # 计算预测评分
        numerator = 0
        denominator = 0
        
        for similar_user, similarity in similar_users.items():
            if similarity > 0:  # 只考虑正相似度
                rating = self.user_item_ratings.loc[similar_user, item_id]
                if rating > 0:  # 确保该用户对该物品有评分
                    numerator += similarity * rating
                    denominator += abs(similarity)
        
        if denominator == 0:
            return self.global_mean
            
        predicted_rating = numerator / denominator
        
        # 确保评分在合理范围内
        return max(0.5, min(5.0, predicted_rating))
    
    def recommend(self, user_id, n_recommendations=10, exclude_rated=True):
        """
        为用户推荐物品
        
        Args:
            user_id: 用户ID
            n_recommendations: 推荐数量
            exclude_rated: 是否排除已评分的物品
            
        Returns:
            list: 推荐的物品ID列表
        """
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        if user_id not in self.user_similarity.index:
            # 新用户，返回热门物品
            popular_items = self.user_item_ratings.sum().nlargest(n_recommendations)
            return popular_items.index.tolist()
            
        # 获取用户未评分的物品
        user_ratings = self.user_item_ratings.loc[user_id]
        
        if exclude_rated:
            unrated_items = user_ratings[user_ratings == 0].index
        else:
            unrated_items = self.user_item_ratings.columns
            
        # 计算对所有未评分物品的预测评分
        predictions = {}
        for item in unrated_items:
            pred_rating = self.predict_rating(user_id, item)
            predictions[item] = pred_rating
            
        # 按预测评分排序，返回top N
        recommended_items = sorted(predictions.items(), key=lambda x: x[1], reverse=True)
        return [item for item, rating in recommended_items[:n_recommendations]]
    
    def save_model(self, filepath):
        """保存模型"""
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        model_data = {
            'k_neighbors': self.k_neighbors,
            'user_similarity': self.user_similarity,
            'user_item_ratings': self.user_item_ratings,
            'global_mean': self.global_mean,
            'is_fitted': self.is_fitted
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"UserCF模型已保存到: {filepath}")
    
    def load_model(self, filepath):
        """加载模型"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.k_neighbors = model_data['k_neighbors']
        self.user_similarity = model_data['user_similarity']
        self.user_item_ratings = model_data['user_item_ratings']
        self.global_mean = model_data['global_mean']
        self.is_fitted = model_data['is_fitted']
        
        print(f"UserCF模型已从 {filepath} 加载")


# 测试代码
if __name__ == "__main__":
    # 加载数据
    print("加载训练数据...")
    train_data = pd.read_csv('../train_data.csv')
    print(f"训练数据形状: {train_data.shape}")
    
    # 测试ItemCF
    print("\n=== 测试ItemCF模型 ===")
    item_cf = ItemCF(k_neighbors=20)
    item_cf.fit(train_data)
    
    # 为测试用户推荐
    test_user = train_data['userId'].iloc[0]
    print(f"为用户 {test_user} 推荐 (ItemCF):")
    item_recommendations = item_cf.recommend(test_user, n_recommendations=10)
    print(item_recommendations)
    
    # 测试UserCF
    print("\n=== 测试UserCF模型 ===")
    user_cf = UserCF(k_neighbors=20)
    user_cf.fit(train_data)
    
    print(f"为用户 {test_user} 推荐 (UserCF):")
    user_recommendations = user_cf.recommend(test_user, n_recommendations=10)
    print(user_recommendations)
    
    # 保存模型
    print("\n保存模型...")
    item_cf.save_model('../models/item_cf_model.pkl')
    user_cf.save_model('../models/user_cf_model.pkl')
    
    print("\n协同过滤模型测试完成！")