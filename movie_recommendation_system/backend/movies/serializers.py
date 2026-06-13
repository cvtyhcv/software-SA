from rest_framework import serializers
from .models import Movie

# 电影序列化器
class MovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ['id', 'title', 'original_title', 'director', 'actors', 'genres', 'release_year', 
                  'release_date', 'duration', 'country', 'language', 'synopsis', 'poster_url', 
                  'trailer_url', 'average_rating', 'rating_count', 'copyright_status', 'feature_vector', 
                  'created_by', 'created_at', 'updated_at']

# 电影创建序列化器
class MovieCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ['title', 'original_title', 'director', 'actors', 'genres', 'release_year', 
                  'release_date', 'duration', 'country', 'language', 'synopsis', 'poster_url', 
                  'trailer_url', 'copyright_status', 'feature_vector']

# 电影更新序列化器
class MovieUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ['title', 'original_title', 'director', 'actors', 'genres', 'release_year', 
                  'release_date', 'duration', 'country', 'language', 'synopsis', 'poster_url', 
                  'trailer_url', 'copyright_status', 'feature_vector']

# 电影列表序列化器（简化版）
class MovieListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ['id', 'title', 'poster_url', 'genres', 'release_year', 'average_rating', 'rating_count']