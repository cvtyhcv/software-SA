from django.db import models
import uuid

# 电影模型
class Movie(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200, verbose_name='标题')
    original_title = models.CharField(max_length=200, null=True, blank=True, verbose_name='原始标题')
    director = models.CharField(max_length=100, verbose_name='导演')
    actors = models.JSONField(default=list, null=True, verbose_name='演员列表')
    genres = models.JSONField(default=list, verbose_name='电影类型')
    release_year = models.IntegerField(verbose_name='上映年份')
    release_date = models.DateField(null=True, blank=True, verbose_name='上映日期')
    duration = models.IntegerField(null=True, blank=True, verbose_name='时长（分钟）')
    country = models.CharField(max_length=100, null=True, blank=True, verbose_name='制片国家/地区')
    language = models.CharField(max_length=50, null=True, blank=True, verbose_name='语言')
    synopsis = models.TextField(null=True, blank=True, verbose_name='剧情简介')
    poster_url = models.CharField(max_length=500, null=True, blank=True, verbose_name='海报图片URL')
    trailer_url = models.CharField(max_length=500, null=True, blank=True, verbose_name='预告片URL')
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.0, verbose_name='平均评分')
    rating_count = models.IntegerField(default=0, verbose_name='评分人数')
    copyright_status = models.CharField(max_length=20, default='valid', choices=[('valid', '有效'), ('expired', '过期'), ('removed', '下架')], verbose_name='版权状态')
    feature_vector = models.JSONField(default=dict, null=True, verbose_name='电影特征向量')
    created_by = models.ForeignKey('admins.Admin', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='创建者')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'movies'
        verbose_name = '电影'
        verbose_name_plural = '电影'