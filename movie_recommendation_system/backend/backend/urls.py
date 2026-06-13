"""
URL configuration for backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView
from .views import home, proxy_image

# 导入所有视图集
from users.views import UserViewSet, UserProfileViewSet
from movies.views import MovieViewSet
from recommendations.views import RecommendationEngineViewSet, RecommendationListViewSet
from behaviors.views import UserBehaviorViewSet
from admins.views import AdminViewSet

# 创建单一路由器
router = DefaultRouter()

# 注册所有视图集
router.register(r'users', UserViewSet, basename='user')
router.register(r'profiles', UserProfileViewSet, basename='profile')
router.register(r'movies', MovieViewSet, basename='movie')
router.register(r'recommendation-engines', RecommendationEngineViewSet, basename='recommendation-engine')
router.register(r'recommendations', RecommendationListViewSet, basename='recommendation')
router.register(r'behaviors', UserBehaviorViewSet, basename='behavior')
router.register(r'admins', AdminViewSet, basename='admin')

urlpatterns = [
    path("", home, name='home'),
    path("admin/", admin.site.urls),
    # JWT令牌相关
    path('api/v1/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/v1/auth/verify/', TokenVerifyView.as_view(), name='token_verify'),
    # 图片代理接口
    path('api/v1/proxy/image/', proxy_image, name='proxy_image'),
    # 应用模块URL
    path('api/v1/', include(router.urls)),
]
