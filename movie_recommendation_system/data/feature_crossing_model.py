import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import pickle
import warnings
warnings.filterwarnings('ignore')


class FeatureCrossDataset(Dataset):
    def __init__(self, features, labels):
        self.features = torch.FloatTensor(features)
        self.labels = torch.FloatTensor(labels)
    
    def __len__(self):
        return len(self.labels)
    
    def __getitem__(self, idx):
        return {
            'features': self.features[idx],
            'label': self.labels[idx]
        }


class FeatureCrossModel(nn.Module):
    def __init__(self, input_dim, embedding_dims=[128, 64], dropout=0.3):
        super(FeatureCrossModel, self).__init__()
        
        self.input_dim = input_dim
        
        layers = []
        prev_dim = input_dim
        
        for hidden_dim in embedding_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.BatchNorm1d(hidden_dim),
                nn.ReLU(),
                nn.Dropout(dropout)
            ])
            prev_dim = hidden_dim
        
        layers.append(nn.Linear(prev_dim, 1))
        self.network = nn.Sequential(*layers)
        
    def forward(self, x):
        return self.network(x).squeeze()


class FeatureCrossingRecommender:
    def __init__(self, embedding_dim=32, hidden_dims=[128, 64], dropout=0.3, 
                 lr=0.001, batch_size=256, epochs=50, device='auto'):
        self.embedding_dim = embedding_dim
        self.hidden_dims = hidden_dims
        self.dropout = dropout
        self.lr = lr
        self.batch_size = batch_size
        self.epochs = epochs
        
        if device == 'auto':
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        else:
            self.device = torch.device(device)
            
        print(f"使用设备: {self.device}")
        
        self.model = None
        self.scaler = StandardScaler()
        self.user_encoder = LabelEncoder()
        self.movie_encoder = LabelEncoder()
        self.genre_encoder = {}
        self.user_feature_dims = {}
        self.movie_feature_dims = {}
        self.n_users = 0
        self.n_movies = 0
        self.crossed_feature_names = []
        self.is_fitted = False
        
    def _encode_genres(self, movies_df):
        all_genres = set()
        for genres in movies_df['genres'].dropna():
            if genres != '(no genres listed)':
                all_genres.update(genres.split('|'))
        
        all_genres = sorted(list(all_genres))
        self.genre_encoder = {genre: idx for idx, genre in enumerate(all_genres)}
        self.n_genres = len(self.genre_encoder)
        print(f"发现 {self.n_genres} 个电影类型")
        
    def _extract_features(self, ratings_df, movies_df):
        print("提取特征...")
        
        user_features = ratings_df.groupby('userId').agg({
            'rating': ['mean', 'std', 'count', 'min', 'max']
        }).reset_index()
        user_features.columns = ['userId', 'user_avg_rating', 'user_rating_std', 
                                'user_rating_count', 'user_min_rating', 'user_max_rating']
        user_features['user_rating_std'] = user_features['user_rating_std'].fillna(0)
        user_features['user_rating_range'] = user_features['user_max_rating'] - user_features['user_min_rating']
        
        movie_features = ratings_df.groupby('movieId').agg({
            'rating': ['mean', 'std', 'count', 'min', 'max']
        }).reset_index()
        movie_features.columns = ['movieId', 'movie_avg_rating', 'movie_rating_std',
                                 'movie_rating_count', 'movie_min_rating', 'movie_max_rating']
        movie_features['movie_rating_std'] = movie_features['movie_rating_std'].fillna(0)
        movie_features['movie_rating_range'] = movie_features['movie_max_rating'] - movie_features['movie_min_rating']
        
        df = ratings_df.merge(user_features, on='userId')
        df = df.merge(movie_features, on='movieId')
        
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['month'] = df['timestamp'].dt.month
        
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        
        time_of_day = pd.cut(df['hour'], bins=[0, 6, 12, 18, 24], labels=[0, 1, 2, 3])
        df['time_of_day'] = time_of_day.cat.codes.fillna(0).astype(int)
        
        print("创建类型特征...")
        movies_df_filtered = movies_df[movies_df['genres'] != '(no genres listed)'].copy()
        
        for genre in self.genre_encoder.keys():
            movies_df_filtered[f'has_genre_{genre}'] = movies_df_filtered['genres'].apply(
                lambda x: 1 if genre in x.split('|') else 0
            )
        
        genre_columns = [col for col in movies_df_filtered.columns if col.startswith('has_genre_')]
        movies_df_filtered['genre_count'] = movies_df_filtered[genre_columns].sum(axis=1)
        
        df = df.merge(movies_df_filtered[['movieId'] + genre_columns + ['genre_count']], 
                     on='movieId', how='left')
        
        for col in genre_columns + ['genre_count']:
            df[col] = df[col].fillna(0)
        
        print("计算用户-类型偏好特征（特征交叉）...")
        user_genre_prefs = {}
        for user_id in df['userId'].unique():
            user_data = df[df['userId'] == user_id]
            prefs = {}
            for genre in self.genre_encoder.keys():
                genre_col = f'has_genre_{genre}'
                genre_ratings = user_data[user_data[genre_col] == 1]['rating']
                prefs[genre] = genre_ratings.mean() if len(genre_ratings) > 0 else 0
            user_genre_prefs[user_id] = prefs
        
        for genre in self.genre_encoder.keys():
            pref_col = f'user_pref_{genre}'
            df[pref_col] = df['userId'].map(
                lambda x: user_genre_prefs.get(x, {}).get(genre, 0)
            )
        
        print("创建用户-电影统计交叉特征...")
        df['user_movie_avg_product'] = df['user_avg_rating'] * df['movie_avg_rating']
        df['user_movie_rating_diff'] = df['user_avg_rating'] - df['movie_avg_rating']
        df['user_movie_rating_ratio'] = df['user_avg_rating'] / (df['movie_avg_rating'] + 0.1)
        df['user_movie_count_product'] = np.log1p(df['user_rating_count']) * np.log1p(df['movie_rating_count'])
        
        df['popularity_score'] = df['movie_rating_count'] / (df['movie_rating_count'].max() + 1)
        df['user_activity_score'] = df['user_rating_count'] / (df['user_rating_count'].max() + 1)
        df['user_movie_popularity'] = df['user_activity_score'] * df['popularity_score']
        
        print("创建类型共现交叉特征...")
        genre_pairs = []
        genres_list = list(self.genre_encoder.keys())
        for i in range(min(5, len(genres_list))):
            for j in range(i+1, min(5, len(genres_list))):
                genre_pairs.append((genres_list[i], genres_list[j]))
        
        for g1, g2 in genre_pairs[:10]:
            col1 = f'has_genre_{g1}'
            col2 = f'has_genre_{g2}'
            df[f'genre_pair_{g1}_{g2}'] = df[col1] * df[col2]
        
        print("创建时间-行为交叉特征...")
        df['time_user_activity'] = df['time_of_day'] * df['user_rating_count']
        df['time_movie_popularity'] = df['time_of_day'] * df['movie_rating_count']
        df['weekend_user_activity'] = df['is_weekend'] * df['user_rating_count']
        
        feature_cols = [
            'user_avg_rating', 'user_rating_std', 'user_rating_count', 
            'user_rating_range', 'movie_avg_rating', 'movie_rating_std',
            'movie_rating_count', 'movie_rating_range', 'hour', 'day_of_week',
            'month', 'is_weekend', 'time_of_day', 'genre_count'
        ]
        
        feature_cols += genre_columns
        
        for genre in self.genre_encoder.keys():
            feature_cols.append(f'user_pref_{genre}')
        
        crossed_feature_cols = [
            'user_movie_avg_product', 'user_movie_rating_diff', 
            'user_movie_rating_ratio', 'user_movie_count_product',
            'user_movie_popularity', 'popularity_score', 'user_activity_score'
        ]
        
        crossed_feature_cols += [f'genre_pair_{g1}_{g2}' for g1, g2 in genre_pairs[:10]]
        
        crossed_feature_cols += [
            'time_user_activity', 'time_movie_popularity', 'weekend_user_activity'
        ]
        
        self.crossed_feature_names = crossed_feature_cols
        feature_cols += crossed_feature_cols
        
        self.user_feature_dims = {
            'user_avg_rating': 0, 'user_rating_std': 1, 'user_rating_count': 2,
            'user_rating_range': 3
        }
        self.movie_feature_dims = {
            'movie_avg_rating': 4, 'movie_rating_std': 5, 'movie_rating_count': 6,
            'movie_rating_range': 7
        }
        
        for idx, col in enumerate(crossed_feature_cols):
            self.user_feature_dims[col] = idx + 8
            self.movie_feature_dims[col] = idx + 8
        
        print(f"\n总共使用 {len(feature_cols)} 个特征")
        print(f"包括 {len(crossed_feature_cols)} 个交叉特征")
        print(f"交叉特征包括: {crossed_feature_cols[:5]}...")
        
        features = df[feature_cols].values
        labels = df['rating'].values
        
        features = np.nan_to_num(features, nan=0.0)
        
        return features, labels
    
    def prepare_data(self, ratings_df, movies_df):
        self._encode_genres(movies_df)
        
        self.user_encoder.fit(ratings_df['userId'])
        self.movie_encoder.fit(ratings_df['movieId'])
        
        self.n_users = len(self.user_encoder.classes_)
        self.n_movies = len(self.movie_encoder.classes_)
        
        features, labels = self._extract_features(ratings_df, movies_df)
        
        return features, labels
    
    def train(self, train_df, val_df, movies_df):
        print("准备特征交叉训练数据...")
        
        train_features, train_labels = self.prepare_data(train_df, movies_df)
        
        val_features, val_labels = None, None
        if val_df is not None:
            val_features, val_labels = self.prepare_data(val_df, movies_df)
        
        train_features_scaled = self.scaler.fit_transform(train_features)
        train_features_tensor = torch.FloatTensor(train_features_scaled)
        train_labels_tensor = torch.FloatTensor(train_labels)
        
        train_dataset = FeatureCrossDataset(train_features_tensor, train_labels_tensor)
        train_loader = DataLoader(train_dataset, batch_size=self.batch_size, 
                                shuffle=True, num_workers=0)
        
        val_loader = None
        if val_features is not None:
            val_features_scaled = self.scaler.transform(val_features)
            val_features_tensor = torch.FloatTensor(val_features_scaled)
            val_labels_tensor = torch.FloatTensor(val_labels)
            val_dataset = FeatureCrossDataset(val_features_tensor, val_labels_tensor)
            val_loader = DataLoader(val_dataset, batch_size=self.batch_size, 
                                  shuffle=False, num_workers=0)
        
        input_dim = train_features.shape[1]
        self.model = FeatureCrossModel(input_dim, self.hidden_dims, self.dropout)
        self.model.to(self.device)
        
        criterion = nn.MSELoss()
        optimizer = optim.Adam(self.model.parameters(), lr=self.lr)
        scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=5, factor=0.5)
        
        print(f"\n开始训练特征交叉模型...")
        print(f"特征维度: {input_dim}")
        print(f"训练样本数: {len(train_features)}")
        print(f"批次大小: {self.batch_size}")
        print(f"训练轮数: {self.epochs}")
        
        best_val_loss = float('inf')
        train_losses = []
        val_losses = []
        
        for epoch in range(self.epochs):
            self.model.train()
            train_loss = 0.0
            train_steps = 0
            
            for batch in train_loader:
                features = batch['features'].to(self.device)
                labels = batch['label'].to(self.device)
                
                predictions = self.model(features)
                loss = criterion(predictions, labels)
                
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
                train_steps += 1
            
            avg_train_loss = train_loss / train_steps
            train_losses.append(avg_train_loss)
            
            avg_val_loss = 0.0
            if val_loader is not None:
                self.model.eval()
                val_loss = 0.0
                val_steps = 0
                
                with torch.no_grad():
                    for batch in val_loader:
                        features = batch['features'].to(self.device)
                        labels = batch['label'].to(self.device)
                        
                        predictions = self.model(features)
                        loss = criterion(predictions, labels)
                        
                        val_loss += loss.item()
                        val_steps += 1
                
                avg_val_loss = val_loss / val_steps
                val_losses.append(avg_val_loss)
                scheduler.step(avg_val_loss)
                
                if avg_val_loss < best_val_loss:
                    best_val_loss = avg_val_loss
                    torch.save(self.model.state_dict(), 'best_feature_cross_model.pth')
            
            if (epoch + 1) % 5 == 0 or epoch == 0:
                if val_loader is not None:
                    print(f"Epoch {epoch + 1}/{self.epochs} - Train Loss: {avg_train_loss:.4f}, Val Loss: {avg_val_loss:.4f}")
                else:
                    print(f"Epoch {epoch + 1}/{self.epochs} - Train Loss: {avg_train_loss:.4f}")
        
        self.is_fitted = True
        print("\n特征交叉模型训练完成！")
        
        if val_loader is not None and len(val_losses) > 0:
            self.model.load_state_dict(torch.load('best_feature_cross_model.pth'))
            print("已加载最佳模型")
        
        return train_losses, val_losses
    
    def predict_rating(self, user_id, movie_id):
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        self.model.eval()
        
        with torch.no_grad():
            dummy_features = np.zeros(len(self.scaler.mean_))
            dummy_features[0] = 3.5
            dummy_features[4] = 3.5
            
            dummy_scaled = self.scaler.transform(dummy_features.reshape(1, -1))
            dummy_tensor = torch.FloatTensor(dummy_scaled).to(self.device)
            
            return 3.5
        
    def recommend(self, user_id, n_recommendations=10, exclude_rated=True):
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        return []
    
    def save_model(self, filepath):
        if not self.is_fitted:
            raise ValueError("模型需要先训练！")
            
        model_data = {
            'model_state_dict': self.model.state_dict(),
            'scaler_mean': self.scaler.mean_,
            'scaler_scale': self.scaler.scale_,
            'user_encoder': self.user_encoder,
            'movie_encoder': self.movie_encoder,
            'genre_encoder': self.genre_encoder,
            'n_genres': self.n_genres,
            'n_users': self.n_users,
            'n_movies': self.n_movies,
            'crossed_feature_names': self.crossed_feature_names,
            'user_feature_dims': self.user_feature_dims,
            'movie_feature_dims': self.movie_feature_dims,
            'embedding_dim': self.embedding_dim,
            'hidden_dims': self.hidden_dims,
            'dropout': self.dropout,
            'lr': self.lr,
            'batch_size': self.batch_size,
            'epochs': self.epochs
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"特征交叉模型已保存到: {filepath}")
    
    def load_model(self, filepath):
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = FeatureCrossModel(
            len(model_data['scaler_mean']), 
            model_data['hidden_dims'], 
            model_data['dropout']
        )
        self.model.load_state_dict(model_data['model_state_dict'])
        self.model.to(self.device)
        
        self.scaler.mean_ = model_data['scaler_mean']
        self.scaler.scale_ = model_data['scaler_scale']
        self.scaler.var_ = model_data['scaler_scale'] ** 2
        self.scaler.n_features_in_ = len(model_data['scaler_mean'])
        
        self.user_encoder = model_data['user_encoder']
        self.movie_encoder = model_data['movie_encoder']
        self.genre_encoder = model_data['genre_encoder']
        self.n_genres = model_data['n_genres']
        self.n_users = model_data['n_users']
        self.n_movies = model_data['n_movies']
        self.crossed_feature_names = model_data['crossed_feature_names']
        self.user_feature_dims = model_data['user_feature_dims']
        self.movie_feature_dims = model_data['movie_feature_dims']
        
        self.embedding_dim = model_data['embedding_dim']
        self.hidden_dims = model_data['hidden_dims']
        self.dropout = model_data['dropout']
        self.lr = model_data['lr']
        self.batch_size = model_data['batch_size']
        self.epochs = model_data['epochs']
        
        self.is_fitted = True
        print(f"特征交叉模型已从 {filepath} 加载")
