from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid

# 用户模型
class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_type = models.CharField(max_length=20, default='normal', choices=[('normal', '普通用户'), ('vip', '会员'), ('admin', '管理员')])
    status = models.CharField(max_length=20, default='active', choices=[('active', '激活'), ('inactive', '禁用')])
    interest_tags = models.JSONField(default=list, null=True)
    registration_time = models.DateTimeField(auto_now_add=True)
    last_login_time = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    avatar = models.URLField(max_length=200, null=True, blank=True)  # 添加头像字段
    
    # 自定义权限
    class Meta:
        db_table = 'users'
        verbose_name = '用户'
        verbose_name_plural = '用户'

# 用户画像模型
class UserProfile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    interest_tags = models.JSONField(default=list, null=True)
    genre_preference = models.JSONField(default=dict, null=True)
    director_preference = models.JSONField(default=dict, null=True)
    actor_preference = models.JSONField(default=dict, null=True)
    behavior_summary = models.JSONField(default=dict, null=True)
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_profiles'
        verbose_name = '用户画像'
        verbose_name_plural = '用户画像'