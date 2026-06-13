from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth import get_user_model
from users.models import User
from movies.models import Movie

# 获取用户模型
User = get_user_model()

# 管理员视图集
class AdminViewSet(viewsets.ModelViewSet):
    queryset = User.objects.filter(user_type='admin')
    serializer_class = None
    
    def get_permissions(self):
        # 所有管理员API都需要认证
        return [permissions.IsAuthenticated()]
    
    def get_serializer_class(self):
        # 不再使用独立的管理员序列化器，直接返回None
        return None
    
    # 管理员登录
    @action(detail=False, methods=['post'], url_path='login')
    def admin_login(self, request):
        serializer = AdminLoginSerializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            password = serializer.validated_data['password']
            
            try:
                admin = Admin.objects.get(username=username, status='active')
                # 验证密码
                if check_password(password, admin.password):
                    # 生成JWT令牌
                    refresh = RefreshToken.for_user(admin)
                    
                    return Response({
                        'code': 200,
                        'message': '登录成功',
                        'data': {
                            'token': str(refresh.access_token),
                            'refresh_token': str(refresh),
                            'adminInfo': AdminSerializer(admin).data
                        }
                    })
                else:
                    return Response({'code': 401, 'message': '用户名或密码错误'}, status=status.HTTP_401_UNAUTHORIZED)
            except Admin.DoesNotExist:
                return Response({'code': 401, 'message': '用户名或密码错误'}, status=status.HTTP_401_UNAUTHORIZED)
        return Response({'code': 400, 'message': '登录失败', 'errors': serializer.errors})
    
    # 创建管理员
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            # 加密密码
            serializer.validated_data['password'] = make_password(serializer.validated_data['password'])
            admin = serializer.save()
            return Response({'code': 200, 'message': '管理员创建成功', 'data': AdminSerializer(admin).data})
        return Response({'code': 400, 'message': '管理员创建失败', 'errors': serializer.errors})
    
    # 更新管理员
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response({'code': 200, 'message': '管理员更新成功', 'data': AdminSerializer(serializer.instance).data})
        return Response({'code': 400, 'message': '管理员更新失败', 'errors': serializer.errors})
    
    # 删除管理员
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({'code': 200, 'message': '管理员删除成功'})
    
    # 用户管理：获取用户列表
    @action(detail=False, methods=['get'], url_path='users')
    def get_users(self, request):
        # 获取分页参数
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        
        # 构建查询集
        queryset = User.objects.all()
        
        # 添加搜索条件
        keyword = request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(username__icontains=keyword) | queryset.filter(email__icontains=keyword)
        
        # 添加状态筛选
        status = request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # 计算总数
        total = queryset.count()
        
        # 分页
        users = queryset[(page - 1) * page_size: page * page_size]
        
        # 返回用户数据，使用用户管理序列化器
        from admins.serializers import UserManagementSerializer
        serializer = UserManagementSerializer(users, many=True)
        
        return Response({'code': 200, 'message': '获取用户列表成功', 'data': {'users': serializer.data, 'total': total}})
    
    # 用户管理：获取单个用户
    @action(detail=False, methods=['get'], url_path='users/(?P<user_id>[^/.]+)')
    def get_user(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            from users.serializers import UserSerializer
            serializer = UserSerializer(user)
            return Response({'code': 200, 'message': '获取用户成功', 'data': serializer.data})
        except User.DoesNotExist:
            return Response({'code': 404, 'message': '用户不存在'})
    
    # 用户管理：创建用户
    @action(detail=False, methods=['post'], url_path='users')
    def create_user(self, request):
        # 这里需要实现用户创建逻辑，可以复用用户模块的创建逻辑
        from users.serializers import UserRegisterSerializer
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            from users.serializers import UserSerializer
            return Response({'code': 200, 'message': '用户创建成功', 'data': UserSerializer(user).data})
        return Response({'code': 400, 'message': '用户创建失败', 'errors': serializer.errors})
    
    # 用户管理：更新用户
    @action(detail=False, methods=['put'], url_path='users/(?P<user_id>[^/.]+)')
    def update_user(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            from users.serializers import UserSerializer
            serializer = UserSerializer(user, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({'code': 200, 'message': '用户更新成功', 'data': serializer.data})
            return Response({'code': 400, 'message': '用户更新失败', 'errors': serializer.errors})
        except User.DoesNotExist:
            return Response({'code': 404, 'message': '用户不存在'})
    
    # 用户管理：删除用户
    @action(detail=False, methods=['delete'], url_path='users/(?P<user_id>[^/.]+)')
    def delete_user(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            user.delete()
            return Response({'code': 200, 'message': '用户删除成功'})
        except User.DoesNotExist:
            return Response({'code': 404, 'message': '用户不存在'})
    
    # 电影管理：获取电影列表
    @action(detail=False, methods=['get'], url_path='movies')
    def get_movies(self, request):
        # 获取分页参数
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        
        # 构建查询集
        queryset = Movie.objects.all()
        
        # 添加搜索条件
        keyword = request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(title__icontains=keyword) | queryset.filter(original_title__icontains=keyword)
        
        # 添加类型筛选
        genre = request.query_params.get('genre')
        if genre:
            queryset = queryset.filter(genres__contains=[genre])
        
        # 计算总数
        total = queryset.count()
        
        # 分页
        movies = queryset[(page - 1) * page_size: page * page_size]
        
        # 返回电影数据，使用电影管理序列化器
        from admins.serializers import MovieManagementSerializer
        serializer = MovieManagementSerializer(movies, many=True)
        
        return Response({'code': 200, 'message': '获取电影列表成功', 'data': {'movies': serializer.data, 'total': total}})
    
    # 电影管理：获取单个电影
    @action(detail=False, methods=['get'], url_path='movies/(?P<movie_id>[^/.]+)')
    def get_movie(self, request, movie_id):
        try:
            movie = Movie.objects.get(id=movie_id)
            # 使用电影管理序列化器，包含更多字段
            from admins.serializers import MovieManagementSerializer
            serializer = MovieManagementSerializer(movie)
            return Response({'code': 200, 'message': '获取电影成功', 'data': serializer.data})
        except Movie.DoesNotExist:
            return Response({'code': 404, 'message': '电影不存在'})
    
    # 电影管理：创建电影
    @action(detail=False, methods=['post'], url_path='movies')
    def create_movie(self, request):
        # 复用电影模块的创建逻辑
        from movies.serializers import MovieCreateSerializer
        serializer = MovieCreateSerializer(data=request.data)
        if serializer.is_valid():
            # 移除created_by参数，因为我们没有使用Admin模型
            movie = serializer.save()
            from admins.serializers import MovieManagementSerializer
            return Response({'code': 200, 'message': '电影创建成功', 'data': MovieManagementSerializer(movie).data})
        return Response({'code': 400, 'message': '电影创建失败', 'errors': serializer.errors})
    
    # 电影管理：更新电影
    @action(detail=False, methods=['put'], url_path='movies/(?P<movie_id>[^/.]+)')
    def update_movie(self, request, movie_id):
        try:
            movie = Movie.objects.get(id=movie_id)
            from movies.serializers import MovieUpdateSerializer
            serializer = MovieUpdateSerializer(movie, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                from admins.serializers import MovieManagementSerializer
                return Response({'code': 200, 'message': '电影更新成功', 'data': MovieManagementSerializer(serializer.instance).data})
            return Response({'code': 400, 'message': '电影更新失败', 'errors': serializer.errors})
        except Movie.DoesNotExist:
            return Response({'code': 404, 'message': '电影不存在'})
    
    # 电影管理：删除电影
    @action(detail=False, methods=['delete'], url_path='movies/(?P<movie_id>[^/.]+)')
    def delete_movie(self, request, movie_id):
        try:
            movie = Movie.objects.get(id=movie_id)
            movie.delete()
            return Response({'code': 200, 'message': '电影删除成功'})
        except Movie.DoesNotExist:
            return Response({'code': 404, 'message': '电影不存在'})
    
    # 系统监控：获取系统概览
    @action(detail=False, methods=['get'], url_path='dashboard')
    def get_dashboard(self, request):
        # 从User模型获取数据，兼容普通用户的admin类型
        total_users = User.objects.count()
        total_movies = Movie.objects.count()
        active_users = User.objects.filter(status='active').count()
        
        # 计算评分总数
        from behaviors.models import UserBehavior
        total_ratings = UserBehavior.objects.filter(behavior_type='rate').count()
        
        # 计算用户增长（模拟数据，实际项目中需要根据时间计算）
        user_growth = 15.5
        movie_growth = 8.2
        rating_growth = 23.7
        
        # 今日活跃用户（模拟数据，实际项目中需要根据时间过滤）
        daily_active_users = active_users // 10
        daily_active_change = 5.2
        
        # 构造符合前端预期的数据格式
        dashboard_data = {
            'stats': {
                'total_users': total_users,
                'user_growth': user_growth,
                'total_movies': total_movies,
                'movie_growth': movie_growth,
                'daily_active_users': daily_active_users,
                'daily_active_change': daily_active_change,
                'total_ratings': total_ratings,
                'rating_growth': rating_growth
            },
            'recent_activities': []
        }
        
        return Response({'code': 200, 'message': '获取仪表盘数据成功', 'data': dashboard_data})
    
    # 系统监控：获取系统指标
    @action(detail=False, methods=['get'], url_path='monitor/metrics')
    def get_system_metrics(self, request):
        # 模拟系统指标数据
        metrics_data = {
            'system_status': 'running',
            'server_ip': '127.0.0.1',
            'current_time': '2026-01-11 21:30:00',
            'uptime': '24h 30m 15s',
            'api_stats': {
                'total_requests': 12500,
                'success_rate': 98.5,
                'avg_response_time': 150
            },
            'db_stats': {
                'total_queries': 8900,
                'avg_query_time': 30,
                'connection_count': 15
            },
            'resource_usage': {
                'cpu': 45.2,
                'memory': 68.7,
                'disk': 75.3
            }
        }
        
        return Response({'code': 200, 'message': '获取系统指标成功', 'data': metrics_data})
    
    # 系统监控：获取系统日志
    @action(detail=False, methods=['get'], url_path='monitor/logs')
    def get_system_logs(self, request):
        # 模拟系统日志数据
        logs = [
            {
                'id': 1,
                'level': 'info',
                'message': '系统启动成功',
                'timestamp': '2026-01-11 21:00:00',
                'source': 'system'
            },
            {
                'id': 2,
                'level': 'warning',
                'message': 'CPU使用率超过阈值',
                'timestamp': '2026-01-11 21:15:30',
                'source': 'monitor'
            },
            {
                'id': 3,
                'level': 'error',
                'message': 'API请求失败',
                'timestamp': '2026-01-11 21:20:15',
                'source': 'api'
            },
            {
                'id': 4,
                'level': 'info',
                'message': '用户登录成功',
                'timestamp': '2026-01-11 21:25:45',
                'source': 'auth'
            },
            {
                'id': 5,
                'level': 'debug',
                'message': '数据库查询完成',
                'timestamp': '2026-01-11 21:28:30',
                'source': 'db'
            }
        ]
        
        return Response({'code': 200, 'message': '获取系统日志成功', 'data': {'logs': logs}})
    
    # 系统监控：获取最近请求
    @action(detail=False, methods=['get'], url_path='monitor/requests')
    def get_recent_requests(self, request):
        # 模拟最近请求数据
        requests = [
            {
                'id': 1,
                'method': 'GET',
                'url': '/api/v1/movies/',
                'status': 200,
                'response_time': 120,
                'client_ip': '127.0.0.1',
                'timestamp': '2026-01-11 21:29:00'
            },
            {
                'id': 2,
                'method': 'POST',
                'url': '/api/v1/behaviors/',
                'status': 201,
                'response_time': 80,
                'client_ip': '127.0.0.1',
                'timestamp': '2026-01-11 21:28:45'
            },
            {
                'id': 3,
                'method': 'GET',
                'url': '/api/v1/admins/dashboard/',
                'status': 200,
                'response_time': 200,
                'client_ip': '127.0.0.1',
                'timestamp': '2026-01-11 21:28:30'
            },
            {
                'id': 4,
                'method': 'GET',
                'url': '/api/v1/users/me/',
                'status': 200,
                'response_time': 50,
                'client_ip': '127.0.0.1',
                'timestamp': '2026-01-11 21:28:15'
            },
            {
                'id': 5,
                'method': 'GET',
                'url': '/api/v1/movies/01a9ce2e-52d9-4506-8ba3-3c91523b85f3/',
                'status': 404,
                'response_time': 30,
                'client_ip': '127.0.0.1',
                'timestamp': '2026-01-11 21:28:00'
            }
        ]
        
        return Response({'code': 200, 'message': '获取最近请求成功', 'data': {'requests': requests}})