import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

# 设置图表样式和中文支持
plt.style.use('default')
sns.set_style("whitegrid")
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class MovieDataExploration:
    def __init__(self, data_path="ml-latest-small"):
        self.data_path = data_path
        self.ratings = None
        self.movies = None
        self.load_data()
    
    def load_data(self):
        """加载评分和电影数据"""
        print("正在加载数据...")
        self.ratings = pd.read_csv(f"{self.data_path}/ratings.csv")
        self.movies = pd.read_csv(f"{self.data_path}/movies.csv")
        
        print(f"评分数据形状: {self.ratings.shape}")
        print(f"电影数据形状: {self.movies.shape}")
        print("\n评分数据前5行:")
        print(self.ratings.head())
        print("\n电影数据前5行:")
        print(self.movies.head())
    
    def basic_statistics(self):
        """基础统计分析"""
        print("\n=== 基础统计信息 ===")
        print(f"总评分数量: {len(self.ratings)}")
        print(f"用户数: {self.ratings['userId'].nunique()}")
        print(f"电影数: {self.ratings['movieId'].nunique()}")
        print(f"评分范围: {self.ratings['rating'].min()} - {self.ratings['rating'].max()}")
        print(f"平均评分: {self.ratings['rating'].mean():.2f}")
        print(f"评分标准差: {self.ratings['rating'].std():.2f}")
        
        # 评分分布
        print("\n评分分布:")
        rating_dist = self.ratings['rating'].value_counts().sort_index()
        for rating, count in rating_dist.items():
            print(f"评分 {rating}: {count} 次 ({count/len(self.ratings)*100:.1f}%)")
    
    def user_rating_distribution(self):
        """用户评分次数分布分析"""
        print("\n=== 用户评分次数分析 ===")
        user_rating_counts = self.ratings['userId'].value_counts()
        
        print(f"用户评分次数统计:")
        print(f"平均每个用户评分次数: {user_rating_counts.mean():.1f}")
        print(f"中位数: {user_rating_counts.median():.1f}")
        print(f"最大值: {user_rating_counts.max()}")
        print(f"最小值: {user_rating_counts.min()}")
        
        # 长尾分布可视化
        plt.figure(figsize=(12, 5))
        
        plt.subplot(1, 2, 1)
        plt.hist(user_rating_counts, bins=50, alpha=0.7, color='skyblue', edgecolor='black')
        plt.xlabel('用户评分次数')
        plt.ylabel('用户数量')
        plt.title('用户评分次数分布（直方图）')
        plt.yscale('log')
        
        plt.subplot(1, 2, 2)
        sorted_counts = np.sort(user_rating_counts.values)[::-1]
        plt.plot(range(1, len(sorted_counts) + 1), sorted_counts, 'b-', alpha=0.7)
        plt.xlabel('用户排名')
        plt.ylabel('评分次数')
        plt.title('用户评分次数长尾分布')
        plt.yscale('log')
        
        plt.tight_layout()
        plt.savefig("user_rating_distribution.png", dpi=300, bbox_inches="tight")
        plt.show()
        
        return user_rating_counts
    
    def movie_rating_distribution(self):
        """电影评分分布分析"""
        print("\n=== 电影评分分析 ===")
        movie_stats = self.ratings.groupby('movieId').agg({
            'rating': ['count', 'mean', 'std']
        }).round(2)
        movie_stats.columns = ['rating_count', 'avg_rating', 'rating_std']
        
        print(f"电影评分次数统计:")
        print(f"平均每部电影被评分次数: {movie_stats['rating_count'].mean():.1f}")
        print(f"中位数: {movie_stats['rating_count'].median():.1f}")
        print(f"最大值: {movie_stats['rating_count'].max()}")
        print(f"最小值: {movie_stats['rating_count'].min()}")
        
        print(f"\n电影平均评分统计:")
        print(f"平均评分: {movie_stats['avg_rating'].mean():.2f}")
        print(f"中位数: {movie_stats['avg_rating'].median():.2f}")
        print(f"最高评分: {movie_stats['avg_rating'].max():.2f}")
        print(f"最低评分: {movie_stats['avg_rating'].min():.2f}")
        
        # 可视化
        plt.figure(figsize=(12, 5))
        
        plt.subplot(1, 2, 1)
        plt.hist(movie_stats['rating_count'], bins=50, alpha=0.7, color='lightcoral', edgecolor='black')
        plt.xlabel('电影被评分次数')
        plt.ylabel('电影数量')
        plt.title('电影被评分次数分布')
        plt.yscale('log')
        
        plt.subplot(1, 2, 2)
        plt.hist(movie_stats['avg_rating'], bins=30, alpha=0.7, color='lightgreen', edgecolor='black')
        plt.xlabel('电影平均评分')
        plt.ylabel('电影数量')
        plt.title('电影平均评分分布')
        
        plt.tight_layout()
        plt.savefig("movie_rating_distribution.png", dpi=300, bbox_inches="tight")
        plt.show()
        
        return movie_stats
    
    def genre_analysis(self):
        """电影类型分析"""
        print("\n=== 电影类型分析 ===")
        
        # 解析电影类型
        all_genres = []
        for genres_str in self.movies['genres']:
            genres = genres_str.split('|')
            all_genres.extend(genres)
        
        genre_counts = Counter(all_genres)
        print(f"共有 {len(genre_counts)} 种不同的电影类型")
        print("\n各类型电影数量:")
        
        for genre, count in genre_counts.most_common():
            percentage = count / len(self.movies) * 100
            print(f"{genre}: {count} 部 ({percentage:.1f}%)")
        
        # 可视化
        plt.figure(figsize=(12, 8))
        
        # 类型分布条形图
        genres, counts = zip(*genre_counts.most_common())
        plt.subplot(2, 1, 1)
        bars = plt.bar(range(len(genres)), counts, color='steelblue', alpha=0.7)
        plt.xlabel('电影类型')
        plt.ylabel('电影数量')
        plt.title('各类型电影数量分布')
        plt.xticks(range(len(genres)), genres, rotation=45, ha='right')
        
        # 添加数值标签
        for bar, count in zip(bars, counts):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, 
                    str(count), ha='center', va='bottom', fontsize=8)
        
        # 类型占比饼图（前10种）
        plt.subplot(2, 1, 2)
        top_genres = genres[:10]
        top_counts = counts[:10]
        other_count = sum(counts[10:])
        if other_count > 0:
            top_genres = list(top_genres) + ['其他']
            top_counts = list(top_counts) + [other_count]
        
        plt.pie(top_counts, labels=top_genres, autopct='%1.1f%%', startangle=90)
        plt.title('电影类型占比（前10种）')
        
        plt.tight_layout()
        plt.savefig("genre_analysis.png", dpi=300, bbox_inches="tight")
        plt.show()
        
        return genre_counts
    
    def filter_cold_start_data(self, min_user_ratings=5, min_movie_ratings=5):
        """过滤冷门数据"""
        print(f"\n=== 过滤冷门数据 ===")
        print(f"过滤条件：用户评分次数 >= {min_user_ratings}, 电影被评分次数 >= {min_movie_ratings}")
        
        # 计算用户和电影的评分次数
        user_counts = self.ratings['userId'].value_counts()
        movie_counts = self.ratings['movieId'].value_counts()
        
        # 找出活跃用户和热门电影
        active_users = user_counts[user_counts >= min_user_ratings].index
        popular_movies = movie_counts[movie_counts >= min_movie_ratings].index
        
        print(f"原始数据：{len(self.ratings)} 条评分")
        print(f"原始用户：{self.ratings['userId'].nunique()} 人")
        print(f"原始电影：{self.ratings['movieId'].nunique()} 部")
        
        # 过滤数据
        filtered_ratings = self.ratings[
            (self.ratings['userId'].isin(active_users)) & 
            (self.ratings['movieId'].isin(popular_movies))
        ]
        
        print(f"\n过滤后数据：{len(filtered_ratings)} 条评分")
        print(f"过滤后用户：{filtered_ratings['userId'].nunique()} 人")
        print(f"过滤后电影：{filtered_ratings['movieId'].nunique()} 部")
        print(f"数据保留率：{len(filtered_ratings)/len(self.ratings)*100:.1f}%")
        
        return filtered_ratings
    
    def create_label_encoding(self, filtered_ratings):
        """创建标签编码"""
        print(f"\n=== 创建标签编码 ===")
        
        # 创建用户和电影的映射
        unique_users = sorted(filtered_ratings['userId'].unique())
        unique_movies = sorted(filtered_ratings['movieId'].unique())
        
        user_to_idx = {user: idx for idx, user in enumerate(unique_users)}
        movie_to_idx = {movie: idx for idx, movie in enumerate(unique_movies)}
        
        # 创建编码后的数据
        encoded_ratings = filtered_ratings.copy()
        encoded_ratings['user_idx'] = encoded_ratings['userId'].map(user_to_idx)
        encoded_ratings['movie_idx'] = encoded_ratings['movieId'].map(movie_to_idx)
        
        print(f"用户ID映射：{len(unique_users)} 个用户")
        print(f"电影ID映射：{len(unique_movies)} 部电影")
        print(f"用户ID范围：0 - {len(unique_users)-1}")
        print(f"电影ID范围：0 - {len(unique_movies)-1}")
        
        return encoded_ratings, user_to_idx, movie_to_idx
    
    def split_train_test(self, encoded_ratings, test_size=0.2, random_state=42):
        """拆分训练集和测试集"""
        print(f"\n=== 数据集拆分 ===")
        print(f"训练集比例：{1-test_size*100:.0f}%")
        print(f"测试集比例：{test_size*100:.0f}%")
        
        from sklearn.model_selection import train_test_split
        
        # 按用户分层抽样，确保训练集和测试集都有足够的用户
        train_data, test_data = train_test_split(
            encoded_ratings, 
            test_size=test_size, 
            random_state=random_state,
            stratify=encoded_ratings['userId']
        )
        
        print(f"训练集：{len(train_data)} 条评分")
        print(f"测试集：{len(test_data)} 条评分")
        print(f"训练集用户：{train_data['userId'].nunique()} 人")
        print(f"测试集用户：{test_data['userId'].nunique()} 人")
        print(f"训练集电影：{train_data['movieId'].nunique()} 部")
        print(f"测试集电影：{test_data['movieId'].nunique()} 部")
        
        return train_data, test_data
    
    def run_full_analysis(self):
        """运行完整的数据分析流程"""
        print("开始完整的数据分析流程...")
        
        # 1. 基础统计
        self.basic_statistics()
        
        # 2. 用户评分分布分析
        user_rating_counts = self.user_rating_distribution()
        
        # 3. 电影评分分布分析
        movie_stats = self.movie_rating_distribution()
        
        # 4. 类型分析
        genre_counts = self.genre_analysis()
        
        # 5. 过滤冷门数据
        filtered_ratings = self.filter_cold_start_data(min_user_ratings=5, min_movie_ratings=5)
        
        # 6. 标签编码
        encoded_ratings, user_to_idx, movie_to_idx = self.create_label_encoding(filtered_ratings)
        
        # 7. 数据集拆分
        train_data, test_data = self.split_train_test(encoded_ratings, test_size=0.2)
        
        print("\n=== 分析完成 ===")
        return {
            'original_ratings': self.ratings,
            'filtered_ratings': filtered_ratings,
            'encoded_ratings': encoded_ratings,
            'train_data': train_data,
            'test_data': test_data,
            'user_to_idx': user_to_idx,
            'movie_to_idx': movie_to_idx,
            'user_rating_counts': user_rating_counts,
            'movie_stats': movie_stats,
            'genre_counts': genre_counts
        }

# 主函数
if __name__ == "__main__":
    # 创建数据分析实例
    analyzer = MovieDataExploration(data_path="ml-latest-small")
    
    # 运行完整分析
    results = analyzer.run_full_analysis()
    
    print("\n数据探索和分析完成！生成的图表已保存为PNG文件。")