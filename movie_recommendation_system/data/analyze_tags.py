import pandas as pd
import collections

# 读取标签数据
tags_df = pd.read_csv('ml-latest-small/tags.csv')

# 统计标签频次
tag_counts = collections.Counter(tags_df['tag'])

print('=== 项目标签统计 ===')
print(f'总标签数量: {len(tags_df)}')
print(f'独特标签数量: {len(tag_counts)}')
print(f'平均每部电影标签数: {len(tags_df) / len(tags_df["movieId"].unique()):.1f}')
print(f'平均每个用户标签数: {len(tags_df) / len(tags_df["userId"].unique()):.1f}')

print('\n=== 最热门的20个标签 ===')
for i, (tag, count) in enumerate(tag_counts.most_common(20), 1):
    print(f'{i:2d}. {tag:<25} ({count:>3}次)')

print('\n=== 标签类型分析 ===')
# 分析标签类型
actor_tags = [tag for tag in tag_counts.keys() if any(name in tag.lower() for name in ['al pacino', 'tom hardy', 'leonardo', 'christina', 'robin'])]
genre_tags = [tag for tag in tag_counts.keys() if any(genre in tag.lower() for genre in ['comedy', 'romantic', 'dark', 'black', 'fantasy', 'sci-fi'])]
emotion_tags = [tag for tag in tag_counts.keys() if any(emotion in tag.lower() for emotion in ['funny', 'inspirational', 'beautiful', 'epic', 'bloody'])]

print(f'演员相关标签: {len(actor_tags)}个')
print(f'类型相关标签: {len(genre_tags)}个') 
print(f'情感相关标签: {len(emotion_tags)}个')