from rest_framework import viewsets, status, filters
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db import transaction
from django.core.cache import cache
from .models import UserBehavior
from .serializers import UserBehaviorSerializer, RatingBehaviorSerializer, CollectBehaviorSerializer, CommentBehaviorSerializer, ViewBehaviorSerializer, BehaviorHistorySerializer
from movies.models import Movie

# 用户行为视图集
class UserBehaviorViewSet(viewsets.ModelViewSet):
    queryset = UserBehavior.objects.all()
    serializer_class = UserBehaviorSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['movie__title', 'comment']
    ordering_fields = ['timestamp', 'created_at']
    
    def get_queryset(self):
        # 普通用户只能查看自己的行为记录
        queryset = super().get_queryset()
        if not self.request.user.is_superuser:
            queryset = queryset.filter(user=self.request.user)
        return queryset
    
    def list(self, request, *args, **kwargs):
        # 处理评论列表查询，返回所有用户对这部电影的评论
        behavior_type = request.query_params.get('type')
        movie_id = request.query_params.get('movie_id')
        page = int(request.query_params.get('page', 1))
        limit = int(request.query_params.get('limit', 10))
        
        # 如果是查询评论列表，返回所有用户对这部电影的评论
        if behavior_type == 'comment' and movie_id:
            # 构建查询集
            queryset = UserBehavior.objects.filter(
                behavior_type='comment',
                movie_id=movie_id
            )
            
            # 排序处理
            queryset = queryset.order_by('-timestamp')
            
            # 分页处理
            start = (page - 1) * limit
            end = start + limit
            paginated_queryset = queryset[start:end]
            
            # 构建返回数据
            behaviors_data = []
            for behavior in paginated_queryset:
                behaviors_data.append({
                    'id': behavior.id,
                    'user': {
                        'id': behavior.user.id,
                        'username': behavior.user.username
                    },
                    'movie': {
                        'id': behavior.movie.id,
                        'title': behavior.movie.title
                    },
                    'behavior_type': behavior.behavior_type,
                    'rating': behavior.rating,
                    'comment': behavior.comment,
                    'timestamp': behavior.timestamp.strftime('%Y-%m-%d %H:%M:%S')
                })
            
            return Response({
                'code': 200,
                'message': '获取评论列表成功',
                'data': {
                    'behaviors': behaviors_data,
                    'total': queryset.count()
                }
            })
        # 如果是查询收藏状态，返回当前用户对这部电影的收藏状态
        elif behavior_type == 'collect' and movie_id:
            # 构建查询集
            queryset = UserBehavior.objects.filter(
                behavior_type='collect',
                movie_id=movie_id,
                user=request.user
            )
            
            # 构建返回数据
            behaviors_data = []
            for behavior in queryset:
                behaviors_data.append({
                    'id': behavior.id,
                    'user': {
                        'id': behavior.user.id,
                        'username': behavior.user.username
                    },
                    'movie': {
                        'id': behavior.movie.id,
                        'title': behavior.movie.title
                    },
                    'behavior_type': behavior.behavior_type,
                    'timestamp': behavior.timestamp.strftime('%Y-%m-%d %H:%M:%S')
                })
            
            return Response({
                'code': 200,
                'message': '获取收藏状态成功',
                'data': {
                    'behaviors': behaviors_data,
                    'total': queryset.count()
                }
            })
        # 否则使用默认的list方法
        return super().list(request, *args, **kwargs)
    
    # 评分电影
    @action(detail=False, methods=['post'], url_path='rate')
    def rate_movie(self, request):
        serializer = RatingBehaviorSerializer(data=request.data)
        if serializer.is_valid():
            movie = serializer.validated_data['movie']
            rating = serializer.validated_data['rating']
            user = request.user
            
            with transaction.atomic():
                # 检查是否已经评分
                behavior, created = UserBehavior.objects.update_or_create(
                    user=user,
                    movie=movie,
                    behavior_type='rate',
                    defaults={
                        'rating': rating
                    }
                )
                
                # 更新电影的平均评分
                self._update_movie_rating(movie)
                
                # 清除用户的推荐缓存
                self._clear_user_recommendation_cache(user)
            
            return Response({'code': 200, 'message': '评分成功', 'data': UserBehaviorSerializer(behavior).data})
        return Response({'code': 400, 'message': '评分失败', 'errors': serializer.errors})
    
    # 收藏电影
    @action(detail=False, methods=['post'], url_path='collect')
    def collect_movie(self, request):
        serializer = CollectBehaviorSerializer(data=request.data)
        if serializer.is_valid():
            movie = serializer.validated_data['movie']
            user = request.user
            
            # 检查是否已经收藏
            existing_behavior = UserBehavior.objects.filter(
                user=user,
                movie=movie,
                behavior_type='collect'
            ).first()
            
            if existing_behavior:
                return Response({'code': 400, 'message': '您已经收藏过这部电影'})
            
            with transaction.atomic():
                behavior = UserBehavior.objects.create(
                    user=user,
                    movie=movie,
                    behavior_type='collect'
                )
                
                # 清除用户的推荐缓存
                self._clear_user_recommendation_cache(user)
            
            return Response({'code': 200, 'message': '收藏成功', 'data': UserBehaviorSerializer(behavior).data})
        return Response({'code': 400, 'message': '收藏失败', 'errors': serializer.errors})
    
    # 取消收藏（按电影ID）
    @action(detail=False, methods=['delete'], url_path='collect/(?P<movie_id>[^/.]+)')
    def cancel_collect(self, request, movie_id):
        user = request.user
        
        with transaction.atomic():
            deleted_count, _ = UserBehavior.objects.filter(
                user=user,
                movie_id=movie_id,
                behavior_type='collect'
            ).delete()
            
            if deleted_count > 0:
                # 清除用户的推荐缓存
                self._clear_user_recommendation_cache(user)
                return Response({'code': 200, 'message': '取消收藏成功'})
            else:
                return Response({'code': 404, 'message': '未找到收藏记录'})
    
    # 取消收藏（按收藏ID）
    @action(detail=False, methods=['delete'], url_path='favorites/(?P<favorite_id>[^/.]+)')
    def cancel_favorite(self, request, favorite_id):
        user = request.user
        
        with transaction.atomic():
            try:
                behavior = UserBehavior.objects.get(
                    id=favorite_id,
                    user=user,
                    behavior_type='collect'
                )
                behavior.delete()
                
                # 清除用户的推荐缓存
                self._clear_user_recommendation_cache(user)
                
                return Response({'code': 200, 'message': '取消收藏成功'})
            except UserBehavior.DoesNotExist:
                return Response({'code': 404, 'message': '未找到收藏记录'})
    
    # 评论电影
    @action(detail=False, methods=['post'], url_path='comment')
    def comment_movie(self, request):
        serializer = CommentBehaviorSerializer(data=request.data)
        if serializer.is_valid():
            movie = serializer.validated_data['movie']
            comment = serializer.validated_data['comment']
            user = request.user
            
            with transaction.atomic():
                behavior = UserBehavior.objects.create(
                    user=user,
                    movie=movie,
                    behavior_type='comment',
                    comment=comment
                )
            
            return Response({'code': 200, 'message': '评论成功', 'data': UserBehaviorSerializer(behavior).data})
        return Response({'code': 400, 'message': '评论失败', 'errors': serializer.errors})
    
    # 浏览电影（记录浏览行为）
    @action(detail=False, methods=['post'], url_path='view')
    def view_movie(self, request):
        serializer = ViewBehaviorSerializer(data=request.data)
        if serializer.is_valid():
            movie = serializer.validated_data['movie']
            duration = serializer.validated_data.get('duration', 0)
            user = request.user
            
            with transaction.atomic():
                behavior = UserBehavior.objects.create(
                    user=user,
                    movie=movie,
                    behavior_type='view',
                    duration=duration
                )
                
                # 清除用户的推荐缓存
                self._clear_user_recommendation_cache(user)
            
            return Response({'code': 200, 'message': '浏览记录成功', 'data': UserBehaviorSerializer(behavior).data})
        return Response({'code': 400, 'message': '浏览记录失败', 'errors': serializer.errors})
    
    # 获取浏览历史
    @action(detail=False, methods=['get'], url_path='history')
    def get_history(self, request):
        user = request.user
        page = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 20)
        sort_by = request.query_params.get('sort_by', 'date_desc')
        genre = request.query_params.get('genre', None)
        start_date = request.query_params.get('start_date', None)
        end_date = request.query_params.get('end_date', None)
        
        # 只获取浏览行为
        queryset = UserBehavior.objects.filter(user=user, behavior_type='view')
        
        # 添加类型筛选 - 使用更通用的方式，避免SQLite不支持的contains操作
        if genre:
            # 使用icontains匹配JSON字符串中的类型
            queryset = queryset.filter(movie__genres__icontains=genre)
        
        # 添加日期范围筛选
        if start_date:
            queryset = queryset.filter(timestamp__gte=start_date)
        if end_date:
            queryset = queryset.filter(timestamp__lte=end_date)
        
        # 排序处理
        if sort_by == 'date_desc':
            queryset = queryset.order_by('-timestamp')
        elif sort_by == 'date_asc':
            queryset = queryset.order_by('timestamp')
        elif sort_by == 'rating_desc':
            queryset = queryset.order_by('-movie__average_rating')
        elif sort_by == 'rating_asc':
            queryset = queryset.order_by('movie__average_rating')
        
        # 分页处理
        start = (int(page) - 1) * int(page_size)
        end = start + int(page_size)
        paginated_queryset = queryset[start:end]
        
        # 构建返回数据
        histories_data = []
        for behavior in paginated_queryset:
            histories_data.append({
                'id': behavior.id,
                'movie': {
                    'id': behavior.movie.id,
                    'title': behavior.movie.title,
                    'poster_url': behavior.movie.poster_url,
                    'genres': behavior.movie.genres,
                    'average_rating': behavior.movie.average_rating,
                    'duration': behavior.movie.duration
                },
                'watch_time': behavior.timestamp,
                'watch_progress': 0,
                'watch_duration': behavior.duration
            })
        
        return Response({
            'code': 200,
            'message': '获取历史记录成功',
            'data': {
                'histories': histories_data,
                'total': queryset.count()
            }
        })
    
    # 删除单个历史记录
    @action(detail=False, methods=['delete'], url_path='history/(?P<history_id>[^/.]+)')
    def delete_history_item(self, request, history_id):
        user = request.user
        
        with transaction.atomic():
            try:
                behavior = UserBehavior.objects.get(
                    id=history_id,
                    user=user,
                    behavior_type='view'
                )
                behavior.delete()
                
                # 清除用户的推荐缓存
                self._clear_user_recommendation_cache(user)
                
                return Response({'code': 200, 'message': '删除历史记录成功'})
            except UserBehavior.DoesNotExist:
                return Response({'code': 404, 'message': '未找到历史记录'})
    
    # 清除浏览历史
    @action(detail=False, methods=['delete'], url_path='history/clear')
    def clear_history(self, request):
        user = request.user
        
        with transaction.atomic():
            # 只清除浏览历史
            queryset = UserBehavior.objects.filter(user=user, behavior_type='view')
            deleted_count, _ = queryset.delete()
            
            # 清除用户的推荐缓存
            self._clear_user_recommendation_cache(user)
        
        return Response({'code': 200, 'message': f'成功清除{deleted_count}条历史记录'})
    
    # 获取收藏列表
    @action(detail=False, methods=['get'], url_path='favorites')
    def get_favorites(self, request):
        print(f"User authenticated: {request.user.is_authenticated}")
        print(f"User: {request.user}")
        user = request.user
        page = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 24)
        sort_by = request.query_params.get('sort_by', 'date_desc')
        genre = request.query_params.get('genre', None)
        
        queryset = UserBehavior.objects.filter(
            user=user,
            behavior_type='collect'
        )
        
        # 添加类型筛选
        if genre:
            queryset = queryset.filter(movie__genres__contains=genre)
        
        # 排序处理
        if sort_by == 'date_desc':
            queryset = queryset.order_by('-timestamp')
        elif sort_by == 'date_asc':
            queryset = queryset.order_by('timestamp')
        elif sort_by == 'rating_desc':
            queryset = queryset.order_by('-movie__average_rating')
        elif sort_by == 'rating_asc':
            queryset = queryset.order_by('movie__average_rating')
        
        # 分页处理
        start = (int(page) - 1) * int(page_size)
        end = start + int(page_size)
        paginated_queryset = queryset[start:end]
        
        # 构建返回数据
        favorites_data = []
        for behavior in paginated_queryset:
            favorites_data.append({
                'id': behavior.id,
                'movie': {
                    'id': behavior.movie.id,
                    'title': behavior.movie.title,
                    'poster_url': behavior.movie.poster_url,
                    'genres': behavior.movie.genres,
                    'average_rating': behavior.movie.average_rating,
                    'release_year': behavior.movie.release_year
                },
                'collect_time': behavior.timestamp
            })
        
        return Response({
            'code': 200,
            'message': '获取收藏列表成功',
            'data': {
                'favorites': favorites_data,
                'total': queryset.count()
            }
        })
    
    # 更新电影评分
    def _update_movie_rating(self, movie):
        # 获取该电影的所有有效评分
        ratings = UserBehavior.objects.filter(
            movie=movie,
            behavior_type='rate',
            rating__isnull=False
        ).values_list('rating', flat=True)
        
        if ratings:
            # 使用Decimal来计算平均评分，避免类型转换问题
            from decimal import Decimal, getcontext
            total = sum(ratings)
            count = len(ratings)
            average_rating = Decimal(str(total)) / Decimal(str(count))
            rating_count = count
        else:
            average_rating = Decimal('0.0')
            rating_count = 0
        
        # 更新电影评分
        Movie.objects.filter(id=movie.id).update(
            average_rating=average_rating,
            rating_count=rating_count
        )
    
    # 清除用户的推荐缓存
    def _clear_user_recommendation_cache(self, user):
        try:
            cache_key = f'recommendations:{user.id}'
            cache.delete(cache_key)
        except Exception as e:
            # 如果Redis连接失败，记录错误但不影响主要功能
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"清除推荐缓存失败: {str(e)}")
    
    # 标记不感兴趣
    @action(detail=False, methods=['post'], url_path='uninterested')
    def mark_uninterested(self, request):
        user = request.user
        movie_id = request.data.get('movie_id')
        
        if not movie_id:
            return Response({'code': 400, 'message': '电影ID不能为空'})
        
        with transaction.atomic():
            # 检查是否已经标记
            behavior, created = UserBehavior.objects.update_or_create(
                user=user,
                movie_id=movie_id,
                behavior_type='uninterested',
                defaults={}
            )
            
            # 清除用户的推荐缓存
            self._clear_user_recommendation_cache(user)
        
        return Response({'code': 200, 'message': '标记成功', 'data': UserBehaviorSerializer(behavior).data})