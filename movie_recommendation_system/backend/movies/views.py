from rest_framework import viewsets, filters, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from .models import Movie
from .serializers import MovieSerializer, MovieCreateSerializer, MovieUpdateSerializer, MovieListSerializer

# 电影视图集
class MovieViewSet(viewsets.ModelViewSet):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['release_year', 'country', 'language', 'copyright_status']
    search_fields = ['title', 'original_title', 'director', 'actors']
    ordering_fields = ['release_year', 'average_rating', 'rating_count', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # 获取查询参数
        min_year = self.request.query_params.get('min_year')
        max_year = self.request.query_params.get('max_year')
        min_rating = self.request.query_params.get('min_rating')
        max_rating = self.request.query_params.get('max_rating')
        genre = self.request.query_params.get('genre')
        
        # 年份范围筛选
        if min_year:
            queryset = queryset.filter(release_year__gte=min_year)
        if max_year:
            queryset = queryset.filter(release_year__lte=max_year)
        
        # 评分范围筛选
        if min_rating:
            queryset = queryset.filter(average_rating__gte=min_rating)
        if max_rating:
            queryset = queryset.filter(average_rating__lte=max_rating)
        
        # 类型筛选（Python层面过滤）
        if genre:
            # 获取所有符合条件的电影
            all_movies = list(queryset)
            # Python层面过滤类型
            filtered_movies = [movie for movie in all_movies if genre in movie.genres]
            # 返回过滤后的查询集
            return Movie.objects.filter(id__in=[movie.id for movie in filtered_movies])
        
        return queryset
    
    def get_permissions(self):
        # 公共端点允许匿名访问
        if self.action in ['list', 'retrieve', 'hot', 'movies_by_genre', 'related']:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return MovieCreateSerializer
        elif self.action == 'update' or self.action == 'partial_update':
            return MovieUpdateSerializer
        elif self.action == 'list':
            return MovieListSerializer
        return MovieSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            # 设置创建者为当前用户（如果是管理员）
            if hasattr(request.user, 'admin'):
                serializer.save(created_by=request.user.admin)
            else:
                serializer.save()
            return Response({'code': 200, 'message': '电影创建成功', 'data': MovieSerializer(serializer.instance).data})
        return Response({'code': 400, 'message': '电影创建失败', 'errors': serializer.errors})
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response({'code': 200, 'message': '电影更新成功', 'data': MovieSerializer(serializer.instance).data})
        return Response({'code': 400, 'message': '电影更新失败', 'errors': serializer.errors})
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({'code': 200, 'message': '电影删除成功'})
    
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response({'code': 200, 'message': '获取电影列表成功', 'data': {'movies': serializer.data, 'total': queryset.count()}})
        serializer = self.get_serializer(queryset, many=True)
        return Response({'code': 200, 'message': '获取电影列表成功', 'data': {'movies': serializer.data, 'total': queryset.count()}})
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({'code': 200, 'message': '获取电影详情成功', 'data': serializer.data})
    
    # 热门电影视图
    @action(detail=False, methods=['get'], url_path='hot')
    def hot_movies(self, request):
        limit = request.query_params.get('limit', 20)
        queryset = self.get_queryset().filter(copyright_status='valid').order_by('-rating_count', '-average_rating')[:int(limit)]
        serializer = MovieListSerializer(queryset, many=True)
        return Response({'code': 200, 'message': '获取热门电影成功', 'data': {'movies': serializer.data}})
    
    # 按类型查询电影
    @action(detail=False, methods=['get'], url_path='genre/(?P<genre>[^/.]+)')
    def movies_by_genre(self, request, genre):
        # 先获取所有有效电影
        all_movies = list(self.filter_queryset(self.get_queryset().filter(copyright_status='valid')))
        # Python层面过滤类型
        filtered_movies = [movie for movie in all_movies if genre in movie.genres]
        # 返回过滤后的查询集
        queryset = Movie.objects.filter(id__in=[movie.id for movie in filtered_movies])
        
        # 关闭分页，直接返回所有结果
        limit = request.query_params.get('limit', 10)
        queryset = queryset[:int(limit)]
        
        serializer = MovieListSerializer(queryset, many=True)
        return Response({'code': 200, 'message': f'获取{genre}类型电影成功', 'data': {'movies': serializer.data, 'total': len(serializer.data)}})
    
    # 相关电影推荐
    @action(detail=True, methods=['get'], url_path='related')
    def related_movies(self, request, pk=None):
        movie = self.get_object()
        limit = request.query_params.get('limit', 10)
        # 简单实现：根据类型相似性推荐（在Python层面过滤）
        all_valid_movies = self.get_queryset().filter(
            copyright_status='valid'
        ).exclude(id=movie.id).order_by('-average_rating')
        
        # Python层面过滤具有相似类型的电影
        related_movies_list = []
        for m in all_valid_movies:
            if any(genre in m.genres for genre in movie.genres):
                related_movies_list.append(m)
                if len(related_movies_list) >= int(limit):
                    break
        
        related_movies = related_movies_list
        serializer = MovieListSerializer(related_movies, many=True)
        return Response({'code': 200, 'message': '获取相关电影成功', 'data': {'movies': serializer.data}})