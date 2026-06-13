import pandas as pd
import numpy as np
from collections import defaultdict
import pickle
import os

class BaselineModel:
    """
    基线推荐模型
    包括：
    1. 全局热门推荐（基于最高平均分）
    2. 全局热门推荐（基于最多评价次数）
    """
    
    def __init__(self):
        self.global_avg_rating = None
        self.movie_avg_ratings = None
        self.movie_rating_counts = None
        self.top_movies_by_rating = None
        self.top_movies_by_count = None
        self.is_fitted = False
        
    def fit(self, ratings_df):
        """
        训练基线模型
        
        Args:
            ratings_df: 包含userId, movieId, rating的DataFrame
        """
        print("训练基线模型...")
        
        # 计算全局平均评分
        self.global_avg_rating = ratings_df['rating'].mean()
        print(f"全局平均评分: {self.global_avg_rating:.2f}")
        
        # 计算每部电影的平均评分
        movie_stats = ratings_df.groupby('movieId').agg({
            'rating': ['mean', 'count', 'std']
        }).round(3)
        movie_stats.columns = ['avg_rating', 'rating_count', 'rating_std']
        
        self.movie_avg_ratings = movie_stats['avg_rating'].to_dict()
        self.movie_rating_counts = movie_stats['rating_count'].to_dict()
        
        # 按平均评分排序（过滤掉评分次数少于5的电影）
        filtered_movies = movie_stats[movie_stats['rating_count'] >= 5]
        self.top_movies_by_rating = filtered_movies.sort_values('avg_rating', ascending=False)
        
        # 按评分次数排序
        self.top_movies_by_count = movie_stats.sort_values('rating_count', ascending=False)
        
        self.is_fitted = True
        print("基线模型训练完成！")
        
        # 输出一些统计信息
        print(f"电影总数: {len(self.movie_avg_ratings)}")
        print(f"平均评分最高的电影: {self.top_movies_by_rating.index[0]} (评分: {self.top_movies_by_rating.iloc[0]['avg_rating']})")
        print(f"被评分次数最多的电影: {self.top_movies_by_count.index[0]} (次数: {self.top_movies_by_count.iloc[0]['rating_count']})")
    
    def predict_rating(self, user_id, movie_id):
        """
        预测用户对电影的评分
        
        Args:
            user_id: 用户ID
            movie_id: 电影ID
            
        Returns:
            float: 预测的评分
        """
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        # 如果电影有历史评分，返回该电影的平均评分
        if movie_id in self.movie_avg_ratings:
            return self.movie_avg_ratings[movie_id]
        else:
            # 否则返回全局平均评分
            return self.global_avg_rating
    
    def recommend_by_avg_rating(self, user_id=None, n_recommendations=10, min_rating_count=5):
        """
        基于平均评分推荐热门电影
        
        Args:
            user_id: 用户ID（可选，基线模型不使用）
            n_recommendations: 推荐数量
            min_rating_count: 最小评分次数过滤
            
        Returns:
            list: 推荐的电影ID列表
        """
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        # 过滤掉评分次数少于阈值的电影
        filtered_movies = self.top_movies_by_rating[
            self.top_movies_by_rating['rating_count'] >= min_rating_count
        ]
        
        # 返回评分最高的电影
        recommendations = filtered_movies.head(n_recommendations).index.tolist()
        
        return recommendations
    
    def recommend_by_rating_count(self, user_id=None, n_recommendations=10):
        """
        基于评分次数推荐热门电影
        
        Args:
            user_id: 用户ID（可选，基线模型不使用）
            n_recommendations: 推荐数量
            
        Returns:
            list: 推荐的电影ID列表
        """
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        # 返回被评分次数最多的电影
        recommendations = self.top_movies_by_count.head(n_recommendations).index.tolist()
        
        return recommendations
    
    def get_movie_info(self, movie_id):
        """
        获取电影信息
        
        Args:
            movie_id: 电影ID
            
        Returns:
            dict: 电影信息
        """
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        info = {
            'movie_id': movie_id,
            'avg_rating': self.movie_avg_ratings.get(movie_id, self.global_avg_rating),
            'rating_count': self.movie_rating_counts.get(movie_id, 0)
        }
        
        return info
    
    def save_model(self, filepath):
        """保存模型"""
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        model_data = {
            'global_avg_rating': self.global_avg_rating,
            'movie_avg_ratings': self.movie_avg_ratings,
            'movie_rating_counts': self.movie_rating_counts,
            'top_movies_by_rating': self.top_movies_by_rating,
            'top_movies_by_count': self.top_movies_by_count,
            'is_fitted': self.is_fitted
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"模型已保存到: {filepath}")
    
    def load_model(self, filepath):
        """加载模型"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.global_avg_rating = model_data['global_avg_rating']
        self.movie_avg_ratings = model_data['movie_avg_ratings']
        self.movie_rating_counts = model_data['movie_rating_counts']
        self.top_movies_by_rating = model_data['top_movies_by_rating']
        self.top_movies_by_count = model_data['top_movies_by_count']
        self.is_fitted = model_data['is_fitted']
        
        print(f"模型已从 {filepath} 加载")


class HybridBaselineModel:
    """
    混合基线模型
    结合平均评分和评分次数的推荐策略
    """
    
    def __init__(self, rating_weight=0.7, count_weight=0.3):
        """
        初始化混合基线模型
        
        Args:
            rating_weight: 平均评分的权重
            count_weight: 评分次数的权重
        """
        self.rating_weight = rating_weight
        self.count_weight = count_weight
        self.baseline_model = BaselineModel()
        self.movie_scores = None
        
    def fit(self, ratings_df):
        """训练混合基线模型"""
        print("训练混合基线模型...")
        
        # 训练基础基线模型
        self.baseline_model.fit(ratings_df)
        
        # 计算综合得分
        movie_stats = ratings_df.groupby('movieId').agg({
            'rating': ['mean', 'count']
        }).round(3)
        movie_stats.columns = ['avg_rating', 'rating_count']
        
        # 标准化评分和次数
        movie_stats['normalized_rating'] = (movie_stats['avg_rating'] - movie_stats['avg_rating'].min()) / (movie_stats['avg_rating'].max() - movie_stats['avg_rating'].min())
        movie_stats['normalized_count'] = (movie_stats['rating_count'] - movie_stats['rating_count'].min()) / (movie_stats['rating_count'].max() - movie_stats['rating_count'].min())
        
        # 计算综合得分
        movie_stats['hybrid_score'] = (self.rating_weight * movie_stats['normalized_rating'] + 
                                      self.count_weight * movie_stats['normalized_count'])
        
        self.movie_scores = movie_stats.sort_values('hybrid_score', ascending=False)
        
        print("混合基线模型训练完成！")
        print(f"综合得分最高的电影: {self.movie_scores.index[0]} (得分: {self.movie_scores.iloc[0]['hybrid_score']:.3f})")
    
    def predict_rating(self, user_id, movie_id):
        """
        预测用户对电影的评分
        
        Args:
            user_id: 用户ID
            movie_id: 电影ID
            
        Returns:
            float: 预测的评分
        """
        # 使用基础基线模型的预测
        return self.baseline_model.predict_rating(user_id, movie_id)
    
    def recommend(self, user_id=None, n_recommendations=10, min_rating_count=5):
        """
        基于混合得分推荐
        
        Args:
            user_id: 用户ID（可选）
            n_recommendations: 推荐数量
            min_rating_count: 最小评分次数过滤
            
        Returns:
            list: 推荐的电影ID列表
        """
        if self.movie_scores is None:
            raise ValueError("模型需要先训练！")
            
        # 过滤掉评分次数少于阈值的电影
        filtered_movies = self.movie_scores[self.movie_scores['rating_count'] >= min_rating_count]
        
        # 返回综合得分最高的电影
        recommendations = filtered_movies.head(n_recommendations).index.tolist()
        
        return recommendations
    
    def save_model(self, filepath):
        """保存混合基线模型"""
        if self.movie_scores is None:
            raise ValueError("模型需要先训练！")
            
        model_data = {
            'rating_weight': self.rating_weight,
            'count_weight': self.count_weight,
            'movie_scores': self.movie_scores,
            'baseline_model_data': {
                'global_avg_rating': self.baseline_model.global_avg_rating,
                'movie_avg_ratings': self.baseline_model.movie_avg_ratings,
                'movie_rating_counts': self.baseline_model.movie_rating_counts,
                'top_movies_by_rating': self.baseline_model.top_movies_by_rating,
                'top_movies_by_count': self.baseline_model.top_movies_by_count,
                'is_fitted': self.baseline_model.is_fitted
            }
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"混合基线模型已保存到: {filepath}")
    
    def load_model(self, filepath):
        """加载混合基线模型"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.rating_weight = model_data['rating_weight']
        self.count_weight = model_data['count_weight']
        self.movie_scores = model_data['movie_scores']
        
        # 恢复基础基线模型
        self.baseline_model = BaselineModel()
        baseline_data = model_data['baseline_model_data']
        self.baseline_model.global_avg_rating = baseline_data['global_avg_rating']
        self.baseline_model.movie_avg_ratings = baseline_data['movie_avg_ratings']
        self.baseline_model.movie_rating_counts = baseline_data['movie_rating_counts']
        self.baseline_model.top_movies_by_rating = baseline_data['top_movies_by_rating']
        self.baseline_model.top_movies_by_count = baseline_data['top_movies_by_count']
        self.baseline_model.is_fitted = baseline_data['is_fitted']
        
        print(f"混合基线模型已从 {filepath} 加载")


# 测试代码
if __name__ == "__main__":
    # 加载数据
    print("加载训练数据...")
    train_data = pd.read_csv('../train_data.csv')
    print(f"训练数据形状: {train_data.shape}")
    
    # 测试基线模型
    print("\n=== 测试基线模型 ===")
    baseline = BaselineModel()
    baseline.fit(train_data)
    
    # 基于平均评分推荐
    print("\n基于平均评分的热门推荐 (Top 10):")
    top_by_rating = baseline.recommend_by_avg_rating(n_recommendations=10)
    print(top_by_rating)
    
    # 基于评分次数推荐
    print("\n基于评分次数的热门推荐 (Top 10):")
    top_by_count = baseline.recommend_by_rating_count(n_recommendations=10)
    print(top_by_count)
    
    # 测试混合基线模型
    print("\n=== 测试混合基线模型 ===")
    hybrid_baseline = HybridBaselineModel(rating_weight=0.7, count_weight=0.3)
    hybrid_baseline.fit(train_data)
    
    print("\n混合基线推荐 (Top 10):")
    hybrid_recommendations = hybrid_baseline.recommend(n_recommendations=10)
    print(hybrid_recommendations)
    
    # 保存模型
    print("\n保存模型...")
    baseline.save_model('../models/baseline_model.pkl')
    
    print("\n基线模型测试完成！")