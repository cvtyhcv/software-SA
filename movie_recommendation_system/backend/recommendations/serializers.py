from rest_framework import serializers
from .models import RecommendationEngine, RecommendationList

# 推荐算法引擎序列化器
class RecommendationEngineSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecommendationEngine
        fields = ['id', 'algorithm_type', 'version', 'config_params', 'running_status', 
                  'backup_strategy', 'last_trained_at', 'created_at', 'updated_at']

# 推荐列表序列化器
class RecommendationListSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecommendationList
        fields = ['id', 'user', 'engine', 'movie_ids', 'match_scores', 'recommend_reasons', 
                  'generated_at', 'expires_at', 'cache_status', 'created_at']

# 推荐列表创建序列化器
class RecommendationListCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecommendationList
        fields = ['user', 'engine', 'movie_ids', 'match_scores', 'recommend_reasons', 'expires_at']

# 推荐结果序列化器（用于前端展示）
class RecommendationResultSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    title = serializers.CharField()
    poster_url = serializers.CharField()
    genres = serializers.ListField(child=serializers.CharField())
    release_year = serializers.IntegerField()
    average_rating = serializers.DecimalField(max_digits=3, decimal_places=2)
    match_score = serializers.FloatField()
    recommend_reason = serializers.CharField()
    cache_status = serializers.CharField()