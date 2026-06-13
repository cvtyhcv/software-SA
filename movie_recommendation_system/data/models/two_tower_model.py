import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
import pickle
import warnings
warnings.filterwarnings('ignore')


class MovieDataset(Dataset):
    """电影评分数据集"""
    
    def __init__(self, user_ids, movie_ids, ratings, n_users, n_movies):
        self.user_ids = torch.LongTensor(user_ids)
        self.movie_ids = torch.LongTensor(movie_ids)
        self.ratings = torch.FloatTensor(ratings)
        self.n_users = n_users
        self.n_movies = n_movies
    
    def __len__(self):
        return len(self.ratings)
    
    def __getitem__(self, idx):
        return {
            'user_id': self.user_ids[idx],
            'movie_id': self.movie_ids[idx],
            'rating': self.ratings[idx]
        }


class TwoTowerModel(nn.Module):
    """
    双塔模型 (Two-Tower Model)
    用户塔和物品塔分别学习用户和物品的嵌入表示
    """
    
    def __init__(self, n_users, n_movies, embedding_dim=64, hidden_dim=128, dropout=0.3):
        """
        初始化双塔模型
        
        Args:
            n_users: 用户数量
            n_movies: 电影数量
            embedding_dim: 嵌入维度
            hidden_dim: 隐藏层维度
            dropout: dropout率
        """
        super(TwoTowerModel, self).__init__()
        
        self.n_users = n_users
        self.n_movies = n_movies
        self.embedding_dim = embedding_dim
        
        # 用户塔
        self.user_embedding = nn.Embedding(n_users, embedding_dim)
        self.user_fc1 = nn.Linear(embedding_dim, hidden_dim)
        self.user_fc2 = nn.Linear(hidden_dim, embedding_dim)
        self.user_dropout = nn.Dropout(dropout)
        self.user_bn1 = nn.BatchNorm1d(hidden_dim)
        
        # 电影塔
        self.movie_embedding = nn.Embedding(n_movies, embedding_dim)
        self.movie_fc1 = nn.Linear(embedding_dim, hidden_dim)
        self.movie_fc2 = nn.Linear(hidden_dim, embedding_dim)
        self.movie_dropout = nn.Dropout(dropout)
        self.movie_bn1 = nn.BatchNorm1d(hidden_dim)
        
        # 激活函数
        self.relu = nn.ReLU()
        self.sigmoid = nn.Sigmoid()
        
    def user_tower(self, user_ids):
        """用户塔前向传播"""
        user_embed = self.user_embedding(user_ids)
        user_features = self.relu(self.user_bn1(self.user_fc1(user_embed)))
        user_features = self.user_dropout(user_features)
        user_features = self.user_fc2(user_features)
        return user_features
    
    def movie_tower(self, movie_ids):
        """电影塔前向传播"""
        movie_embed = self.movie_embedding(movie_ids)
        movie_features = self.relu(self.movie_bn1(self.movie_fc1(movie_embed)))
        movie_features = self.movie_dropout(movie_features)
        movie_features = self.movie_fc2(movie_features)
        return movie_features
    
    def forward(self, user_ids, movie_ids):
        """
        前向传播
        
        Args:
            user_ids: 用户ID张量
            movie_ids: 电影ID张量
            
        Returns:
            预测评分
        """
        user_features = self.user_tower(user_ids)
        movie_features = self.movie_tower(movie_ids)
        
        # 计算用户和电影特征的相似度（点积）
        interaction = torch.sum(user_features * movie_features, dim=1)
        
        # 将相似度转换为评分（0-5分）
        predicted_ratings = 5.0 * self.sigmoid(interaction)
        
        return predicted_ratings


class TwoTowerRecommender:
    """
    双塔推荐器
    """
    
    def __init__(self, embedding_dim=64, hidden_dim=128, dropout=0.3, lr=0.001, 
                 batch_size=256, epochs=50, device='auto'):
        """
        初始化双塔推荐器
        
        Args:
            embedding_dim: 嵌入维度
            hidden_dim: 隐藏层维度
            dropout: dropout率
            lr: 学习率
            batch_size: 批次大小
            epochs: 训练轮数
            device: 设备 ('auto', 'cpu', 'cuda')
        """
        self.embedding_dim = embedding_dim
        self.hidden_dim = hidden_dim
        self.dropout = dropout
        self.lr = lr
        self.batch_size = batch_size
        self.epochs = epochs
        
        # 设置设备
        if device == 'auto':
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        else:
            self.device = torch.device(device)
            
        print(f"使用设备: {self.device}")
        
        self.model = None
        self.n_users = None
        self.n_movies = None
        self.user_encoder = None
        self.movie_encoder = None
        self.is_fitted = False
        
    def prepare_data(self, ratings_df):
        """
        准备数据
        
        Args:
            ratings_df: 评分DataFrame
            
        Returns:
            编码后的用户ID、电影ID、评分
        """
        # 编码用户ID和电影ID
        self.user_encoder = LabelEncoder()
        self.movie_encoder = LabelEncoder()
        
        user_ids = self.user_encoder.fit_transform(ratings_df['userId'])
        movie_ids = self.movie_encoder.fit_transform(ratings_df['movieId'])
        ratings = ratings_df['rating'].values
        
        self.n_users = len(self.user_encoder.classes_)
        self.n_movies = len(self.movie_encoder.classes_)
        
        return user_ids, movie_ids, ratings
    
    def train(self, train_df, val_df=None):
        """
        训练模型
        
        Args:
            train_df: 训练数据DataFrame
            val_df: 验证数据DataFrame（可选）
        """
        print("准备训练数据...")
        train_user_ids, train_movie_ids, train_ratings = self.prepare_data(train_df)
        
        # 创建数据加载器
        train_dataset = MovieDataset(train_user_ids, train_movie_ids, train_ratings, 
                                   self.n_users, self.n_movies)
        train_loader = DataLoader(train_dataset, batch_size=self.batch_size, 
                                shuffle=True, num_workers=0)
        
        # 如果有验证数据
        val_loader = None
        if val_df is not None:
            val_user_ids, val_movie_ids, val_ratings = self.prepare_data(val_df)
            val_dataset = MovieDataset(val_user_ids, val_movie_ids, val_ratings,
                                     self.n_users, self.n_movies)
            val_loader = DataLoader(val_dataset, batch_size=self.batch_size,
                                  shuffle=False, num_workers=0)
        
        # 初始化模型
        self.model = TwoTowerModel(self.n_users, self.n_movies, 
                                 self.embedding_dim, self.hidden_dim, self.dropout)
        self.model.to(self.device)
        
        # 定义损失函数和优化器
        criterion = nn.MSELoss()
        optimizer = optim.Adam(self.model.parameters(), lr=self.lr)
        scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=5, factor=0.5)
        
        print(f"开始训练双塔模型...")
        print(f"训练样本数: {len(train_df)}")
        print(f"用户数量: {self.n_users}")
        print(f"电影数量: {self.n_movies}")
        print(f"嵌入维度: {self.embedding_dim}")
        print(f"批次大小: {self.batch_size}")
        print(f"学习率: {self.lr}")
        print(f"训练轮数: {self.epochs}")
        
        best_val_loss = float('inf')
        train_losses = []
        val_losses = []
        
        for epoch in range(self.epochs):
            # 训练阶段
            self.model.train()
            train_loss = 0.0
            train_steps = 0
            
            for batch in train_loader:
                user_ids = batch['user_id'].to(self.device)
                movie_ids = batch['movie_id'].to(self.device)
                ratings = batch['rating'].to(self.device)
                
                # 前向传播
                predictions = self.model(user_ids, movie_ids)
                loss = criterion(predictions, ratings)
                
                # 反向传播
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
                train_steps += 1
            
            avg_train_loss = train_loss / train_steps
            train_losses.append(avg_train_loss)
            
            # 验证阶段
            avg_val_loss = 0.0
            if val_loader is not None:
                self.model.eval()
                val_loss = 0.0
                val_steps = 0
                
                with torch.no_grad():
                    for batch in val_loader:
                        user_ids = batch['user_id'].to(self.device)
                        movie_ids = batch['movie_id'].to(self.device)
                        ratings = batch['rating'].to(self.device)
                        
                        predictions = self.model(user_ids, movie_ids)
                        loss = criterion(predictions, ratings)
                        
                        val_loss += loss.item()
                        val_steps += 1
                
                avg_val_loss = val_loss / val_steps
                val_losses.append(avg_val_loss)
                scheduler.step(avg_val_loss)
                
                # 保存最佳模型
                if avg_val_loss < best_val_loss:
                    best_val_loss = avg_val_loss
                    torch.save(self.model.state_dict(), 'best_two_tower_model.pth')
            
            # 打印训练进度
            if (epoch + 1) % 5 == 0 or epoch == 0:
                if val_loader is not None:
                    print(f"Epoch {epoch + 1}/{self.epochs} - Train Loss: {avg_train_loss:.4f}, Val Loss: {avg_val_loss:.4f}")
                else:
                    print(f"Epoch {epoch + 1}/{self.epochs} - Train Loss: {avg_train_loss:.4f}")
        
        self.is_fitted = True
        print("双塔模型训练完成！")
        
        # 加载最佳模型（如果存在验证集）
        if val_loader is not None and os.path.exists('best_two_tower_model.pth'):
            self.model.load_state_dict(torch.load('best_two_tower_model.pth'))
            print("已加载最佳模型")
        
        return train_losses, val_losses
    
    def predict_rating(self, user_id, movie_id):
        """
        预测用户对电影的评分
        
        Args:
            user_id: 原始用户ID
            movie_id: 原始电影ID
            
        Returns:
            float: 预测评分
        """
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        self.model.eval()
        
        # 编码用户ID和电影ID
        try:
            encoded_user_id = self.user_encoder.transform([user_id])[0]
            encoded_movie_id = self.movie_encoder.transform([movie_id])[0]
        except ValueError:
            # 如果用户或电影不在训练集中，返回平均评分
            return 3.5
        
        # 转换为张量
        user_tensor = torch.LongTensor([encoded_user_id]).to(self.device)
        movie_tensor = torch.LongTensor([encoded_movie_id]).to(self.device)
        
        with torch.no_grad():
            prediction = self.model(user_tensor, movie_tensor)
            
        return prediction.item()
    
    def recommend(self, user_id, n_recommendations=10, exclude_rated=True):
        """
        为用户推荐电影
        
        Args:
            user_id: 原始用户ID
            n_recommendations: 推荐数量
            exclude_rated: 是否排除已评分的电影
            
        Returns:
            list: 推荐的电影ID列表
        """
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        self.model.eval()
        
        # 如果用户不在训练集中，返回热门电影
        try:
            encoded_user_id = self.user_encoder.transform([user_id])[0]
        except ValueError:
            # 返回训练集中平均评分最高的电影
            movie_scores = {}
            for movie_id in self.movie_encoder.classes_:
                movie_scores[movie_id] = 3.5  # 默认评分
            
            sorted_movies = sorted(movie_scores.items(), key=lambda x: x[1], reverse=True)
            return [movie_id for movie_id, score in sorted_movies[:n_recommendations]]
        
        # 获取所有电影
        all_movie_ids = self.movie_encoder.classes_
        
        # 计算对所有电影的预测评分
        predictions = {}
        
        # 批量预测以提高效率
        batch_size = 100
        self.model.eval()
        
        with torch.no_grad():
            for i in range(0, len(all_movie_ids), batch_size):
                batch_movie_ids = all_movie_ids[i:i+batch_size]
                
                # 编码ID
                encoded_user_ids = torch.LongTensor([encoded_user_id] * len(batch_movie_ids)).to(self.device)
                encoded_movie_ids = torch.LongTensor(self.movie_encoder.transform(batch_movie_ids)).to(self.device)
                
                # 预测
                batch_predictions = self.model(encoded_user_ids, encoded_movie_ids)
                
                # 存储预测结果
                for movie_id, prediction in zip(batch_movie_ids, batch_predictions):
                    predictions[movie_id] = prediction.item()
        
        # 按预测评分排序
        sorted_predictions = sorted(predictions.items(), key=lambda x: x[1], reverse=True)
        
        return [movie_id for movie_id, score in sorted_predictions[:n_recommendations]]
    
    def save_model(self, filepath):
        """保存模型"""
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        model_data = {
            'model_state_dict': self.model.state_dict(),
            'n_users': self.n_users,
            'n_movies': self.n_movies,
            'embedding_dim': self.embedding_dim,
            'hidden_dim': self.hidden_dim,
            'dropout': self.dropout,
            'user_encoder': self.user_encoder,
            'movie_encoder': self.movie_encoder,
            'is_fitted': self.is_fitted
        }
        
        torch.save(model_data, filepath)
        print(f"双塔模型已保存到: {filepath}")
    
    def load_model(self, filepath, device='auto'):
        """加载模型"""
        if device == 'auto':
            device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        model_data = torch.load(filepath, map_location=device)
        
        # 恢复模型参数
        self.n_users = model_data['n_users']
        self.n_movies = model_data['n_movies']
        self.embedding_dim = model_data['embedding_dim']
        self.hidden_dim = model_data['hidden_dim']
        self.dropout = model_data['dropout']
        self.user_encoder = model_data['user_encoder']
        self.movie_encoder = model_data['movie_encoder']
        self.is_fitted = model_data['is_fitted']
        self.device = device
        
        # 重新创建模型并加载权重
        self.model = TwoTowerModel(self.n_users, self.n_movies, self.embedding_dim, 
                                 self.hidden_dim, self.dropout)
        self.model.load_state_dict(model_data['model_state_dict'])
        self.model.to(self.device)
        
        print(f"双塔模型已从 {filepath} 加载")


# 测试代码
if __name__ == "__main__":
    # 加载数据
    print("加载训练数据...")
    train_data = pd.read_csv('../train_data.csv')
    print(f"训练数据形状: {train_data.shape}")
    
    # 测试双塔模型
    print("\n=== 测试双塔模型 ===")
    
    # 使用较小的参数进行快速测试
    two_tower = TwoTowerRecommender(
        embedding_dim=32,
        hidden_dim=64,
        dropout=0.2,
        lr=0.001,
        batch_size=128,
        epochs=10,
        device='auto'
    )
    
    # 训练模型
    two_tower.train(train_data)
    
    # 测试推荐
    test_user = train_data['userId'].iloc[0]
    print(f"为用户 {test_user} 推荐:")
    recommendations = two_tower.recommend(test_user, n_recommendations=10)
    print(recommendations)
    
    # 测试评分预测
    test_movie = train_data['movieId'].iloc[0]
    predicted_rating = two_tower.predict_rating(test_user, test_movie)
    print(f"用户 {test_user} 对电影 {test_movie} 的预测评分: {predicted_rating:.2f}")
    
    # 保存模型
    print("\n保存模型...")
    two_tower.save_model('../models/two_tower_model.pth')
    
    print("\n双塔模型测试完成！")