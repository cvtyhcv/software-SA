from django.db import models
import uuid

# 推荐算法引擎模型
class RecommendationEngine(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    algorithm_type = models.CharField(max_length=50, choices=[('collaborative_filtering', '协同过滤'), ('content_based', '基于内容'), ('hybrid', '混合')], verbose_name='算法类型')
    version = models.CharField(max_length=20, verbose_name='算法版本号')
    config_params = models.JSONField(default=dict, null=True, verbose_name='配置参数')
    running_status = models.CharField(max_length=20, default='active', choices=[('active', '运行中'), ('stopped', '停止'), ('error', '异常')], verbose_name='运行状态')
    backup_strategy = models.CharField(max_length=100, null=True, blank=True, verbose_name='备用策略')
    last_trained_at = models.DateTimeField(null=True, blank=True, verbose_name='最后训练时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'recommendation_engines'
        verbose_name = '推荐算法引擎'
        verbose_name_plural = '推荐算法引擎'

# 推荐列表模型
class RecommendationList(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='recommendation_lists', verbose_name='用户')
    engine = models.ForeignKey(RecommendationEngine, on_delete=models.SET_NULL, null=True, blank=True, related_name='recommendation_lists', verbose_name='推荐引擎')
    movie_ids = models.JSONField(default=list, verbose_name='电影ID列表')
    match_scores = models.JSONField(default=dict, null=True, verbose_name='匹配度评分')
    recommend_reasons = models.JSONField(default=dict, null=True, verbose_name='推荐理由')
    generated_at = models.DateTimeField(auto_now_add=True, verbose_name='生成时间')
    expires_at = models.DateTimeField(verbose_name='过期时间')
    cache_status = models.CharField(max_length=20, default='active', choices=[('active', '有效'), ('expired', '过期')], verbose_name='缓存状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'recommendation_lists'
        verbose_name = '推荐列表'
        verbose_name_plural = '推荐列表'