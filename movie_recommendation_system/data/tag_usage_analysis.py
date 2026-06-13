import pandas as pd
import collections

# 读取标签数据
tags_df = pd.read_csv('ml-latest-small/tags.csv')
movies_df = pd.read_csv('ml-latest-small/movies.csv')

print('=== 标签数据概览 ===')
print(f'总标签数量: {len(tags_df)}')
print(f'独特标签数量: {len(tags_df["tag"].unique())}')
print(f'标签用户数量: {len(tags_df["userId"].unique())}')
print(f'标签电影数量: {len(tags_df["movieId"].unique())}')

# 统计标签频次
tag_counts = collections.Counter(tags_df['tag'])

print('\n=== 最热门的20个标签 ===')
for i, (tag, count) in enumerate(tag_counts.most_common(20), 1):
    print(f'{i:2d}. {tag:<30} ({count:>3}次)')

print('\n=== 标签类型分析 ===')
# 分析不同类型标签
actor_keywords = ['al pacino', 'tom hardy', 'leonardo', 'christina', 'robin', 'brad pitt', 'johnny depp', 'meryl streep']
genre_keywords = ['comedy', 'romantic', 'dark', 'black', 'fantasy', 'sci-fi', 'horror', 'action', 'drama']
emotion_keywords = ['funny', 'inspirational', 'beautiful', 'epic', 'bloody', 'scary', 'sad', 'happy', 'touching']
director_keywords = ['martin scorsese', 'christopher nolan', 'quentin tarantino', 'steven spielberg']
theme_keywords = ['time travel', 'twist ending', 'coming of age', 'true story', 'based on novel']

actor_tags = [tag for tag in tag_counts.keys() if any(keyword in tag.lower() for keyword in actor_keywords)]
genre_tags = [tag for tag in tag_counts.keys() if any(keyword in tag.lower() for keyword in genre_keywords)]
emotion_tags = [tag for tag in tag_counts.keys() if any(keyword in tag.lower() for keyword in emotion_keywords)]
director_tags = [tag for tag in tag_counts.keys() if any(keyword in tag.lower() for keyword in director_keywords)]
theme_tags = [tag for tag in tag_counts.keys() if any(keyword in tag.lower() for keyword in theme_keywords)]

print(f'演员相关标签: {len(actor_tags)}个')
print(f'类型相关标签: {len(genre_tags)}个') 
print(f'情感相关标签: {len(emotion_tags)}个')
print(f'导演相关标签: {len(director_tags)}个')
print(f'主题相关标签: {len(theme_tags)}个')

print('\n=== 当前模型对标签的使用情况 ===')
print('1. 基线模型 (BaselineModel):')
print('   - 仅使用评分数据，未使用标签')
print('   - 依赖: userId, movieId, rating')

print('\n2. 协同过滤 (ItemCF/UserCF):')
print('   - 仅使用评分数据，未使用标签')
print('   - 依赖: userId, movieId, rating')

print('\n3. 双塔模型 (TwoTowerModel):')
print('   - 仅使用评分数据，未使用标签')
print('   - 依赖: userId, movieId, rating')

print('\n4. 集成模型 (EnsembleRecommender):')
print('   - 仅使用评分数据，未使用标签')
print('   - 依赖: userId, movieId, rating')

print('\n=== 标签的潜在用途 ===')
print('1. 内容特征提取:')
print('   - 电影类型标签 → 内容特征')
print('   - 情感标签 → 用户偏好特征')
print('   - 演员/导演标签 → 明星效应')

print('\n2. 冷启动解决:')
print('   - 新用户: 基于标签的相似用户推荐')
print('   - 新电影: 基于标签的相似电影推荐')

print('\n3. 多模态推荐:')
print('   - 标签 + 评分 → 混合推荐')
print('   - 标签权重 → 个性化调优')

print('\n=== 建议的标签使用方案 ===')
print('1. 标签嵌入 (Tag Embedding):')
print('   - 将标签转换为向量表示')
print('   - 用于计算电影相似度')

print('\n2. 标签权重模型:')
print('   - 用户-标签偏好矩阵')
print('   - 标签-电影关联矩阵')

print('\n3. 混合推荐策略:')
print('   - 协同过滤 + 基于标签的内容推荐')
print('   - 动态权重调整')