from rest_framework import serializers
from .models import Admin
from users.models import User
from movies.models import Movie

# 管理员序列化器
class AdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = Admin
        fields = ['id', 'username', 'permission_level', 'status', 'created_at', 'updated_at']

# 管理员登录序列化器
class AdminLoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(write_only=True, required=True)

# 管理员创建序列化器
class AdminCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, min_length=8)
    
    class Meta:
        model = Admin
        fields = ['username', 'password', 'permission_level', 'status']

# 管理员更新序列化器
class AdminUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Admin
        fields = ['username', 'permission_level', 'status']

# 用户管理序列化器
class UserManagementSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'user_type', 'interest_tags', 'status', 'registration_time', 'last_login_time', 'created_at', 'updated_at']

# 电影管理序列化器
class MovieManagementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ['id', 'title', 'original_title', 'director', 'actors', 'genres', 'release_year', 
                  'release_date', 'duration', 'country', 'language', 'synopsis', 'poster_url', 
                  'trailer_url', 'average_rating', 'rating_count', 'copyright_status', 'feature_vector', 
                  'created_by', 'created_at', 'updated_at']