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

print("开始详细的类型分析和可视化...")

# 加载数据
ratings = pd.read_csv("ml-latest-small/ratings.csv")
movies = pd.read_csv("ml-latest-small/movies.csv")

# 解析电影类型
print("\n=== 电影类型分析 ===")
all_genres = []
for genres_str in movies['genres']:
    genres = genres_str.split('|')
    all_genres.extend(genres)

genre_counts = Counter(all_genres)
print(f"共有 {len(genre_counts)} 种不同的电影类型")
print("\n各类型电影数量:")

for genre, count in genre_counts.most_common():
    percentage = count / len(movies) * 100
    print(f"{genre}: {count} 部 ({percentage:.1f}%)")

# 创建详细的可视化图表
fig, axes = plt.subplots(2, 2, figsize=(15, 12))

# 1. 用户评分次数长尾分布
print("\n生成用户评分次数长尾分布图...")
user_rating_counts = ratings['userId'].value_counts()
sorted_counts = np.sort(user_rating_counts.values)[::-1]

axes[0, 0].plot(range(1, len(sorted_counts) + 1), sorted_counts, 'b-', alpha=0.7, linewidth=1)
axes[0, 0].set_xlabel('用户排名')
axes[0, 0].set_ylabel('评分次数')
axes[0, 0].set_title('用户评分次数长尾分布')
axes[0, 0].set_yscale('log')
axes[0, 0].grid(True, alpha=0.3)

# 2. 电影平均评分分布
print("生成电影平均评分分布图...")
movie_avg_ratings = ratings.groupby('movieId')['rating'].mean()

axes[0, 1].hist(movie_avg_ratings, bins=30, alpha=0.7, color='lightgreen', edgecolor='black')
axes[0, 1].set_xlabel('电影平均评分')
axes[0, 1].set_ylabel('电影数量')
axes[0, 1].set_title('电影平均评分分布')
axes[0, 1].grid(True, alpha=0.3)

# 3. 各类型电影数量（条形图）
print("生成各类型电影数量图...")
genres, counts = zip(*genre_counts.most_common())

axes[1, 0].bar(range(len(genres)), counts, color='steelblue', alpha=0.7)
axes[1, 0].set_xlabel('电影类型')
axes[1, 0].set_ylabel('电影数量')
axes[1, 0].set_title('各类型电影数量分布')
axes[1, 0].set_xticks(range(len(genres)))
axes[1, 0].set_xticklabels(genres, rotation=45, ha='right')
axes[1, 0].grid(True, alpha=0.3)

# 4. 各类型电影占比（饼图，前10种）
print("生成各类型电影占比饼图...")
top_genres = genres[:10]
top_counts = counts[:10]
other_count = sum(counts[10:])

if other_count > 0:
    top_genres = list(top_genres) + ['其他']
    top_counts = list(top_counts) + [other_count]

colors = plt.cm.Set3(np.linspace(0, 1, len(top_genres)))
wedges, texts, autotexts = axes[1, 1].pie(top_counts, labels=top_genres, autopct='%1.1f%%', 
                                         startangle=90, colors=colors)
axes[1, 1].set_title('电影类型占比（前10种）')

# 调整饼图字体大小
for autotext in autotexts:
    autotext.set_fontsize(8)
for text in texts:
    text.set_fontsize(8)

plt.tight_layout()
plt.savefig('detailed_analysis.png', dpi=300, bbox_inches='tight')
plt.show()

# 创建评分分布图
print("\n生成评分分布图...")
plt.figure(figsize=(12, 8))

# 评分分布
plt.subplot(2, 2, 1)
ratings['rating'].hist(bins=10, alpha=0.7, color='skyblue', edgecolor='black')
plt.title('评分分布')
plt.xlabel('评分')
plt.ylabel('频次')
plt.grid(True, alpha=0.3)

# 用户评分次数分布（直方图）
plt.subplot(2, 2, 2)
user_rating_counts.hist(bins=30, alpha=0.7, color='lightcoral', edgecolor='black')
plt.title('用户评分次数分布')
plt.xlabel('评分次数')
plt.ylabel('用户数量')
plt.yscale('log')
plt.grid(True, alpha=0.3)

# 电影被评分次数分布
movie_rating_counts = ratings.groupby('movieId').size()
plt.subplot(2, 2, 3)
movie_rating_counts.hist(bins=30, alpha=0.7, color='orange', edgecolor='black')
plt.title('电影被评分次数分布')
plt.xlabel('被评分次数')
plt.ylabel('电影数量')
plt.yscale('log')
plt.grid(True, alpha=0.3)

# 评分随时间变化趋势（按年份）
plt.subplot(2, 2, 4)
ratings['timestamp'] = pd.to_datetime(ratings['timestamp'], unit='s')
ratings['year'] = ratings['timestamp'].dt.year
yearly_ratings = ratings.groupby('year')['rating'].mean()
plt.plot(yearly_ratings.index, yearly_ratings.values, 'go-', alpha=0.7)
plt.title('年度平均评分趋势')
plt.xlabel('年份')
plt.ylabel('平均评分')
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('rating_analysis.png', dpi=300, bbox_inches='tight')
plt.show()

# 生成统计报告
print("\n=== 详细统计报告 ===")
print(f"数据集基本信息:")
print(f"- 总评分数量: {len(ratings):,}")
print(f"- 用户数: {ratings['userId'].nunique():,}")
print(f"- 电影数: {ratings['movieId'].nunique():,}")
print(f"- 评分范围: {ratings['rating'].min()} - {ratings['rating'].max()}")
print(f"- 平均评分: {ratings['rating'].mean():.2f}")
print(f"- 评分标准差: {ratings['rating'].std():.2f}")

print(f"\n用户行为分析:")
print(f"- 平均每个用户评分次数: {user_rating_counts.mean():.1f}")
print(f"- 用户评分次数中位数: {user_rating_counts.median():.1f}")
print(f"- 最活跃用户的评分次数: {user_rating_counts.max():,}")
print(f"- 最不活跃用户的评分次数: {user_rating_counts.min():,}")

print(f"\n电影分析:")
print(f"- 平均每部电影被评分次数: {movie_rating_counts.mean():.1f}")
print(f"- 电影被评分次数中位数: {movie_rating_counts.median():.1f}")
print(f"- 最受欢迎电影的被评分次数: {movie_rating_counts.max():,}")
print(f"- 最冷门电影被评分次数: {movie_rating_counts.min():,}")

print(f"\n类型分析:")
print(f"- 电影类型总数: {len(genre_counts)}")
print(f"- 最常见的类型: {genres[0]} ({counts[0]} 部)")
print(f"- 最罕见的类型: {genres[-1]} ({counts[-1]} 部)")

print("\n所有图表已保存完成！")
print("- detailed_analysis.png: 详细分析图表")
print("- rating_analysis.png: 评分分析图表")