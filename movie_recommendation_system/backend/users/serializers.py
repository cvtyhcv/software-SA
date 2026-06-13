from rest_framework import serializers
from .models import User, UserProfile
from django.contrib.auth.hashers import make_password

# 用户注册序列化器
class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8, required=True)
    password2 = serializers.CharField(write_only=True, min_length=8, required=True)
    
    class Meta:
        model = User
        fields = ['username', 'password', 'password2', 'email', 'interest_tags']
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError("密码不一致")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password2')
        validated_data['password'] = make_password(validated_data['password'])
        user = User.objects.create(**validated_data)
        # 创建用户画像
        UserProfile.objects.create(user=user, interest_tags=validated_data.get('interest_tags', []))
        return user

# 用户登录序列化器
class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(write_only=True, required=True)

# 用户信息序列化器
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'user_type', 'interest_tags', 'registration_time', 'last_login_time', 'avatar']

# 用户画像序列化器
class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['id', 'interest_tags', 'genre_preference', 'director_preference', 'actor_preference', 'behavior_summary', 'last_updated']