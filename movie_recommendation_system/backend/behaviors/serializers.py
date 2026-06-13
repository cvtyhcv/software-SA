from rest_framework import serializers
from .models import UserBehavior
from movies.models import Movie

# 用户行为序列化器
class UserBehaviorSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserBehavior
        fields = ['id', 'user', 'movie', 'behavior_type', 'rating', 'comment', 'duration', 'timestamp', 'created_at']

# 评分行为序列化器
class RatingBehaviorSerializer(serializers.ModelSerializer):
    movie = serializers.PrimaryKeyRelatedField(queryset=Movie.objects.all(), required=True)
    
    class Meta:
        model = UserBehavior
        fields = ['movie', 'rating']
        extra_kwargs = {
            'rating': {'required': True}
        }

# 收藏行为序列化器
class CollectBehaviorSerializer(serializers.ModelSerializer):
    movie = serializers.PrimaryKeyRelatedField(queryset=Movie.objects.all(), required=True)
    
    class Meta:
        model = UserBehavior
        fields = ['movie']

# 评论行为序列化器
class CommentBehaviorSerializer(serializers.ModelSerializer):
    movie = serializers.PrimaryKeyRelatedField(queryset=Movie.objects.all(), required=True)
    
    class Meta:
        model = UserBehavior
        fields = ['movie', 'comment']
        extra_kwargs = {
            'comment': {'required': True, 'min_length': 1}
        }

# 浏览行为序列化器
class ViewBehaviorSerializer(serializers.ModelSerializer):
    movie = serializers.PrimaryKeyRelatedField(queryset=Movie.objects.all(), required=True)
    
    class Meta:
        model = UserBehavior
        fields = ['movie', 'duration']

# 行为历史序列化器（简化版）
class BehaviorHistorySerializer(serializers.ModelSerializer):
    movie_title = serializers.SerializerMethodField()
    movie_poster = serializers.SerializerMethodField()
    
    def get_movie_title(self, obj):
        return obj.movie.title if obj.movie else ''
    
    def get_movie_poster(self, obj):
        return obj.movie.poster_url if obj.movie else ''
    
    class Meta:
        model = UserBehavior
        fields = ['id', 'behavior_type', 'rating', 'comment', 'duration', 'timestamp', 'movie_title', 'movie_poster']