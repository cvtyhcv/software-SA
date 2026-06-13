from django.db import models
import uuid

# 管理员模型
class Admin(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(max_length=50, unique=True, verbose_name='用户名')
    password = models.CharField(max_length=255, verbose_name='密码')
    permission_level = models.CharField(max_length=20, default='normal', choices=[('super', '超级管理员'), ('normal', '普通管理员')], verbose_name='权限等级')
    status = models.CharField(max_length=20, default='active', choices=[('active', '激活'), ('inactive', '禁用')], verbose_name='状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'admins'
        verbose_name = '管理员'
        verbose_name_plural = '管理员'