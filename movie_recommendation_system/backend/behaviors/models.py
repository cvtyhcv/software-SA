from django.db import models
import uuid

# 用户行为模型
class UserBehavior(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='behaviors', verbose_name='用户')
    movie = models.ForeignKey('movies.Movie', on_delete=models.CASCADE, related_name='behaviors', verbose_name='电影')
    behavior_type = models.CharField(max_length=20, choices=[('view', '浏览'), ('rate', '评分'), ('collect', '收藏'), ('comment', '评论'), ('uninterested', '不感兴趣')], verbose_name='行为类型')
    rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True, verbose_name='评分值')
    comment = models.TextField(null=True, blank=True, verbose_name='评论内容')
    duration = models.IntegerField(null=True, blank=True, verbose_name='停留时长（秒）')
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name='行为发生时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='记录创建时间')
    
    class Meta:
        db_table = 'user_behaviors'
        verbose_name = '用户行为'
        verbose_name_plural = '用户行为'