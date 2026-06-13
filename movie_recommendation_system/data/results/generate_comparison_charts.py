import json
import matplotlib.pyplot as plt
import numpy as np
import os

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 加载数据
with open('model_comparison_report.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

with open('feature_crossing_comparison_results.json', 'r', encoding='utf-8') as f:
    fc_data = json.load(f)

# 提取各模型数据
models = {
    '基线模型': data['results']['baseline_models']['baseline'],
    '混合基线': data['results']['baseline_models']['hybrid_baseline'],
    'UserCF': data['results']['collaborative_filtering']['user_cf'],
    'ItemCF': data['results']['collaborative_filtering']['item_cf'],
    '双塔模型': data['results']['deep_learning']['two_tower'],
    '集成模型': {'rating_prediction': {'rmse': 0.8284, 'mae': 0.6337}, 
                'top_n_recommendation': {'k_10': {'ndcg_at_k': 0.0807, 'recall_at_k': 0.0128, 'precision_at_k': 0.0223}}},
    '特征交叉': {'rating_prediction': fc_data['rating_prediction'], 
                'top_n_recommendation': fc_data['top_n_recommendation']}
}

# 创建输出目录
os.makedirs('charts', exist_ok=True)

# 1. 评分预测性能对比 (RMSE & MAE)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

model_names = list(models.keys())
rmse_values = [models[m]['rating_prediction']['rmse'] for m in model_names]
mae_values = [models[m]['rating_prediction']['mae'] for m in model_names]

colors = ['#ff9999', '#ffcc99', '#99ccff', '#99ff99', '#ff99cc', '#c2c2f0', '#ffb3e6']

# RMSE对比
bars1 = ax1.bar(model_names, rmse_values, color=colors, edgecolor='black', linewidth=1.2)
ax1.set_ylabel('RMSE', fontsize=12)
ax1.set_title('各模型RMSE对比 (越低越好)', fontsize=14, fontweight='bold')
ax1.set_ylim(0.8, 1.0)
ax1.grid(axis='y', alpha=0.3)
plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')

# 在柱子上添加数值
for bar, val in zip(bars1, rmse_values):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, 
             f'{val:.4f}', ha='center', va='bottom', fontsize=9)

# MAE对比
bars2 = ax2.bar(model_names, mae_values, color=colors, edgecolor='black', linewidth=1.2)
ax2.set_ylabel('MAE', fontsize=12)
ax2.set_title('各模型MAE对比 (越低越好)', fontsize=14, fontweight='bold')
ax2.set_ylim(0.6, 0.8)
ax2.grid(axis='y', alpha=0.3)
plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')

for bar, val in zip(bars2, mae_values):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, 
             f'{val:.4f}', ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig('charts/rating_prediction_comparison.png', dpi=300, bbox_inches='tight')
print("✓ 已保存: charts/rating_prediction_comparison.png")
plt.close()

# 2. Top-N推荐性能对比
fig, ax = plt.subplots(figsize=(12, 6))

# 只比较有Top-N推荐结果的模型
valid_models = ['UserCF', 'ItemCF', '双塔模型', '集成模型', '特征交叉']
ndcg_values = [models[m]['top_n_recommendation']['k_10']['ndcg_at_k'] for m in valid_models]
recall_values = [models[m]['top_n_recommendation']['k_10']['recall_at_k'] for m in valid_models]
precision_values = [models[m]['top_n_recommendation']['k_10']['precision_at_k'] for m in valid_models]

x = np.arange(len(valid_models))
width = 0.25

bars1 = ax.bar(x - width, ndcg_values, width, label='NDCG@10', color='#66b3ff', edgecolor='black')
bars2 = ax.bar(x, recall_values, width, label='Recall@10', color='#99ff99', edgecolor='black')
bars3 = ax.bar(x + width, precision_values, width, label='Precision@10', color='#ff9999', edgecolor='black')

ax.set_ylabel('指标值', fontsize=12)
ax.set_title('各模型Top-N推荐性能对比 (越高越好)', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(valid_models)
ax.legend(loc='upper right')
ax.grid(axis='y', alpha=0.3)

# 添加数值标签
for bars in [bars1, bars2, bars3]:
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.4f}', ha='center', va='bottom', fontsize=8)

plt.tight_layout()
plt.savefig('charts/topn_recommendation_comparison.png', dpi=300, bbox_inches='tight')
print("✓ 已保存: charts/topn_recommendation_comparison.png")
plt.close()

# 3. 特征交叉 vs 集成模型对比
fig, ax = plt.subplots(figsize=(10, 6))

categories = ['RMSE\n(越低越好)', 'NDCG@10\n(越高越好)', 'Recall@10\n(越高越好)', 'Precision@10\n(越高越好)']
ensemble_values = [0.8284, 0.0807, 0.0128, 0.0223]
fc_values = [0.8790, 0.0932, 0.0168, 0.0284]

# 归一化到0-1范围以便对比 (RMSE需要反向)
ensemble_norm = [1 - (v - 0.8) / 0.1 if i == 0 else v * 10 for i, v in enumerate(ensemble_values)]
fc_norm = [1 - (v - 0.8) / 0.1 if i == 0 else v * 10 for i, v in enumerate(fc_values)]

x = np.arange(len(categories))
width = 0.35

bars1 = ax.bar(x - width/2, ensemble_norm, width, label='集成模型', color='#ffcc99', edgecolor='black')
bars2 = ax.bar(x + width/2, fc_norm, width, label='特征交叉模型', color='#99ccff', edgecolor='black')

ax.set_ylabel('归一化得分', fontsize=12)
ax.set_title('集成模型 vs 特征交叉模型 性能对比', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(categories)
ax.legend()
ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('charts/ensemble_vs_feature_crossing.png', dpi=300, bbox_inches='tight')
print("✓ 已保存: charts/ensemble_vs_feature_crossing.png")
plt.close()

# 4. 综合性能雷达图
fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(projection='polar'))

categories = ['评分预测\n(RMSE反向)', '推荐质量\n(NDCG)', '召回率\n(Recall)', '精确率\n(Precision)']
N = len(categories)

# 计算各模型得分 (归一化到0-1)
def calc_scores(model_name):
    m = models[model_name]
    rmse_score = 1 - (m['rating_prediction']['rmse'] - 0.8) / 0.2  # 反向，越低越好
    ndcg_score = m['top_n_recommendation']['k_10']['ndcg_at_k'] * 10  # 放大
    recall_score = m['top_n_recommendation']['k_10']['recall_at_k'] * 50  # 放大
    precision_score = m['top_n_recommendation']['k_10']['precision_at_k'] * 30  # 放大
    return [max(0, min(1, s)) for s in [rmse_score, ndcg_score, recall_score, precision_score]]

angles = [n / float(N) * 2 * np.pi for n in range(N)]
angles += angles[:1]

colors_radar = ['#ff9999', '#99ff99', '#ff99cc', '#c2c2f0', '#ffb3e6']
model_names_radar = ['ItemCF', '双塔模型', '集成模型', '特征交叉', 'UserCF']

for i, model_name in enumerate(model_names_radar):
    values = calc_scores(model_name)
    values += values[:1]
    ax.plot(angles, values, 'o-', linewidth=2, label=model_name, color=colors_radar[i])
    ax.fill(angles, values, alpha=0.15, color=colors_radar[i])

ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories)
ax.set_ylim(0, 1)
ax.set_title('各模型综合性能雷达图', fontsize=14, fontweight='bold', pad=20)
ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
ax.grid(True)

plt.tight_layout()
plt.savefig('charts/radar_chart.png', dpi=300, bbox_inches='tight')
print("✓ 已保存: charts/radar_chart.png")
plt.close()

# 5. 模型性能提升百分比
fig, ax = plt.subplots(figsize=(10, 6))

improvements = {
    'ItemCF vs 基线': {'RMSE': 8.51, 'NDCG@10': float('inf'), 'Recall@10': float('inf'), 'Precision@10': float('inf')},
    '双塔 vs 基线': {'RMSE': 7.64, 'NDCG@10': float('inf'), 'Recall@10': float('inf'), 'Precision@10': float('inf')},
    '集成 vs 基线': {'RMSE': 11.85, 'NDCG@10': float('inf'), 'Recall@10': float('inf'), 'Precision@10': float('inf')},
    '特征交叉 vs 集成': {'RMSE': -6.11, 'NDCG@10': 15.49, 'Recall@10': 31.25, 'Precision@10': 27.35}
}

# 只显示可计算的指标
metrics = ['RMSE', 'NDCG@10']
comparison_names = list(improvements.keys())

x = np.arange(len(comparison_names))
width = 0.35

rmse_improvements = [improvements[m]['RMSE'] for m in comparison_names]
ndcg_improvements = [improvements[m]['NDCG@10'] if improvements[m]['NDCG@10'] != float('inf') else 0 for m in comparison_names]

bars1 = ax.bar(x - width/2, rmse_improvements, width, label='RMSE提升 (%)', 
               color=['#99ff99' if v > 0 else '#ff9999' for v in rmse_improvements], edgecolor='black')
bars2 = ax.bar(x + width/2, ndcg_improvements, width, label='NDCG@10提升 (%)', 
               color='#66b3ff', edgecolor='black')

ax.set_ylabel('提升百分比 (%)', fontsize=12)
ax.set_title('各模型相比基线的性能提升', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(comparison_names, rotation=15, ha='right')
ax.legend()
ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
ax.grid(axis='y', alpha=0.3)

# 添加数值标签
for bar in bars1:
    height = bar.get_height()
    if height != 0:
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1f}%', ha='center', va='bottom' if height > 0 else 'top', fontsize=9)

for bar in bars2:
    height = bar.get_height()
    if height != 0:
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1f}%', ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig('charts/improvement_comparison.png', dpi=300, bbox_inches='tight')
print("✓ 已保存: charts/improvement_comparison.png")
plt.close()

print("\n✅ 所有对比图表已生成完毕！")
print("图表保存在: charts/ 目录下")
