from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.utils import timezone
from .models import User, UserProfile
from .serializers import UserRegisterSerializer, UserLoginSerializer, UserSerializer, UserProfileSerializer

# 用户视图集
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    
    def get_permissions(self):
        # 注册和登录端点允许匿名访问
        if self.action in ['register', 'login']:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]
    
    # 注册视图
    @action(detail=False, methods=['post'], url_path='register')
    def register(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({'code': 200, 'message': '注册成功', 'data': UserSerializer(user).data})
        return Response({'code': 400, 'message': '注册失败', 'errors': serializer.errors})
    
    # 登录视图
    @action(detail=False, methods=['post'], url_path='login')
    def login(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            password = serializer.validated_data['password']
            
            # 验证用户
            user = authenticate(username=username, password=password)
            if user:
                # 生成JWT令牌
                refresh = RefreshToken.for_user(user)
                # 更新最后登录时间
                user.last_login_time = timezone.now()
                user.save()
                
                return Response({
                    'code': 200,
                    'message': '登录成功',
                    'data': {
                        'token': str(refresh.access_token),
                        'refresh_token': str(refresh),
                        'userInfo': UserSerializer(user).data
                    }
                })
            return Response({'code': 401, 'message': '用户名或密码错误'}, status=status.HTTP_401_UNAUTHORIZED)
        return Response({'code': 400, 'message': '登录失败', 'errors': serializer.errors})
    
    # 获取当前用户信息
    @action(detail=False, methods=['get'], url_path='me')
    def get_current_user(self, request):
        user = request.user
        serializer = UserSerializer(user)
        return Response({'code': 200, 'message': '获取成功', 'data': serializer.data})
    
    # 更新用户信息
    @action(detail=False, methods=['put'], url_path='me')
    def update_current_user(self, request):
        user = request.user
        serializer = UserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'code': 200, 'message': '更新成功', 'data': serializer.data})
        return Response({'code': 400, 'message': '更新失败', 'errors': serializer.errors})
    
    # 上传头像
    @action(detail=False, methods=['post'], url_path='upload-avatar')
    def upload_avatar(self, request):
        if 'file' not in request.FILES:
            return Response({'code': 400, 'message': '没有提供文件'}, status=status.HTTP_400_BAD_REQUEST)
        
        file = request.FILES['file']
        user = request.user
        
        # 这里使用公共图片服务作为示例，实际项目中应该使用存储服务（如S3）
        # 使用picsum.photos提供的随机图片作为头像
        import random
        avatar_url = f'https://picsum.photos/id/{random.randint(1, 100)}/120/120'
        
        # 更新用户头像
        user.avatar = avatar_url
        user.save()
        
        return Response({'code': 200, 'message': '头像上传成功', 'data': {'avatar_url': avatar_url}})

# 用户画像视图集
class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    
    # 获取当前用户画像
    @action(detail=False, methods=['get'], url_path='me')
    def get_current_user_profile(self, request):
        profile = request.user.profile
        serializer = UserProfileSerializer(profile)
        return Response({'code': 200, 'message': '获取成功', 'data': serializer.data})
    
    # 更新当前用户画像
    @action(detail=False, methods=['put'], url_path='me')
    def update_current_user_profile(self, request):
        profile = request.user.profile
        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'code': 200, 'message': '更新成功', 'data': serializer.data})
        return Response({'code': 400, 'message': '更新失败', 'errors': serializer.errors})
    
    # 更新兴趣标签
    @action(detail=False, methods=['put'], url_path='me/tags')
    def update_interest_tags(self, request):
        profile = request.user.profile
        interest_tags = request.data.get('interest_tags', [])
        if interest_tags:
            profile.interest_tags = interest_tags
            profile.save()
            # 同时更新用户表中的兴趣标签
            request.user.interest_tags = interest_tags
            request.user.save()
            return Response({'code': 200, 'message': '兴趣标签更新成功', 'data': UserProfileSerializer(profile).data})
        return Response({'code': 400, 'message': '兴趣标签不能为空'})
    
    # 获取用户统计信息
    @action(detail=False, methods=['get'], url_path='me/stats')
    def get_user_stats(self, request):
        try:
            # 导入UserBehavior模型
            from behaviors.models import UserBehavior
            
            # 从数据库中查询真实的用户行为数据
            stats = {
                'rated_movies': UserBehavior.objects.filter(user=request.user, behavior_type='rate').count(),
                'favorite_movies': UserBehavior.objects.filter(user=request.user, behavior_type='collect').count(),
                'watched_movies': UserBehavior.objects.filter(user=request.user, behavior_type='view').count(),
                'commented_movies': UserBehavior.objects.filter(user=request.user, behavior_type='comment').count()
            }
            
            return Response({'code': 200, 'message': '获取用户统计成功', 'data': stats})
        except Exception as e:
            print(f"Error in get_user_stats: {e}")
            return Response({'code': 500, 'message': '获取用户统计失败', 'data': {}})