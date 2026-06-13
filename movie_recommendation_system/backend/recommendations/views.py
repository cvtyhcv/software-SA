from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.utils import timezone
from django.core.cache import cache
from django.db import transaction
import uuid
from .models import RecommendationEngine, RecommendationList
from .serializers import RecommendationEngineSerializer, RecommendationListSerializer, RecommendationListCreateSerializer
from movies.models import Movie
from users.models import User, UserProfile
from behaviors.models import UserBehavior

# 推荐算法引擎视图集
class RecommendationEngineViewSet(viewsets.ModelViewSet):
    queryset = RecommendationEngine.objects.all()
    serializer_class = RecommendationEngineSerializer

# 推荐列表视图集
class RecommendationListViewSet(viewsets.ModelViewSet):
    queryset = RecommendationList.objects.all()
    serializer_class = RecommendationListSerializer
    
    def get_serializer_class(self):
        if self.action == 'create':
            return RecommendationListCreateSerializer
        return RecommendationListSerializer
    
    # 获取个性化推荐
    @action(detail=False, methods=['get'], url_path='personalized')
    def get_personalized_recommendations(self, request):
        user = request.user
        cache_key = f'recommendations:{user.id}'
        
        # 尝试从缓存获取推荐结果
        try:
            cached_recommendations = cache.get(cache_key)
            if cached_recommendations and cached_recommendations.get('movies', []):
                return Response({'code': 200, 'message': '获取推荐成功', 'data': cached_recommendations})
        except Exception as e:
            # Redis连接失败，跳过缓存
            print(f"Redis cache error: {e}")
        
        # 检查是否有未过期的推荐列表
        recommendation_list = RecommendationList.objects.filter(
            user=user,
            expires_at__gt=timezone.now(),
            cache_status='active'
        ).order_by('-generated_at').first()
        
        if recommendation_list:
            # 组装推荐结果
            recommendations = self._assemble_recommendation_results(recommendation_list)
            # 检查推荐结果是否为空
            if not recommendations.get('movies', []):
                # 如果为空，生成新的推荐
                recommendations = self._generate_recommendations(user)
            else:
                # 尝试缓存推荐结果
                try:
                    cache.set(cache_key, recommendations, timeout=86400)  # 缓存24小时
                except Exception as e:
                    # Redis连接失败，跳过缓存
                    print(f"Redis cache error: {e}")
            return Response({'code': 200, 'message': '获取推荐成功', 'data': recommendations})
        
        # 生成新的推荐列表
        recommendations = self._generate_recommendations(user)
        # 尝试缓存推荐结果
        try:
            cache.set(cache_key, recommendations, timeout=86400)  # 缓存24小时
        except Exception as e:
            # Redis连接失败，跳过缓存
            print(f"Redis cache error: {e}")
        return Response({'code': 200, 'message': '获取推荐成功', 'data': recommendations})
    
    # 刷新推荐
    @action(detail=False, methods=['post'], url_path='refresh')
    def refresh_recommendations(self, request):
        user = request.user
        cache_key = f'recommendations:{user.id}'
        
        # 清除缓存
        try:
            cache.delete(cache_key)
        except Exception as e:
            # Redis连接失败，跳过缓存清除
            print(f"Redis cache error: {e}")
        
        # 生成新的推荐列表
        recommendations = self._generate_recommendations(user)
        # 尝试缓存推荐结果
        try:
            cache.set(cache_key, recommendations, timeout=86400)  # 缓存24小时
        except Exception as e:
            # Redis连接失败，跳过缓存
            print(f"Redis cache error: {e}")
        
        return Response({'code': 200, 'message': '推荐已刷新', 'data': recommendations})
    
    # 冷启动推荐
    @action(detail=False, methods=['post'], url_path='coldstart')
    def coldstart_recommendations(self, request):
        user = request.user
        tags = request.data.get('tags', [])
        
        if not tags:
            return Response({'code': 400, 'message': '兴趣标签不能为空'})
        
        # 基于兴趣标签推荐
        recommendations = self._coldstart_recommendations(user, tags)
        
        return Response({'code': 200, 'message': '获取冷启动推荐成功', 'data': recommendations})
    
    # 生成推荐结果
    def _generate_recommendations(self, user):
        # 添加日志
        print(f'生成推荐结果，用户: {user}')
        
        # 获取用户画像
        try:
            profile = user.profile
            print(f'用户画像: {profile}, 兴趣标签: {profile.interest_tags}')
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=user, interest_tags=[])
            print(f'创建新用户画像，兴趣标签: {profile.interest_tags}')
        
        # 检查用户是否有足够的行为数据
        behavior_count = UserBehavior.objects.filter(user=user).count()
        print(f'用户行为数据数量: {behavior_count}')
        
        if behavior_count < 5:  # 行为数据不足，使用冷启动推荐
            print(f'行为数据不足，使用冷启动推荐')
            return self._coldstart_recommendations(user, profile.interest_tags)
        
        # 基于内容的推荐
        content_based_recs = self._content_based_recommendation(user, profile)
        print(f'基于内容的推荐数量: {len(content_based_recs)}')
        
        # 基于协同过滤的推荐
        collaborative_recs = self._collaborative_filtering_recommendation(user)
        print(f'基于协同过滤的推荐数量: {len(collaborative_recs)}')
        
        # 融合推荐结果
        merged_recs = self._merge_recommendations(content_based_recs, collaborative_recs)
        print(f'融合后的推荐数量: {len(merged_recs)}')
        
        # 如果没有足够的推荐结果，使用冷启动推荐作为备选
        if len(merged_recs) < 5:
            print(f'推荐结果不足，使用冷启动推荐作为备选')
            coldstart_recs = self._coldstart_recommendations(user, profile.interest_tags)
            return coldstart_recs
        
        # 创建推荐列表记录
        with transaction.atomic():
            # 获取或创建推荐引擎
            engine, _ = RecommendationEngine.objects.get_or_create(
                algorithm_type='hybrid',
                version='1.0',
                defaults={
                    'config_params': {},
                    'running_status': 'active'
                }
            )
            
            # 生成推荐列表
            recommendation_list = RecommendationList.objects.create(
                user=user,
                engine=engine,
                movie_ids=[str(movie_id) for movie_id in merged_recs.keys()],
                match_scores={str(movie_id): score for movie_id, score in merged_recs.items()},
                recommend_reasons={},
                expires_at=timezone.now() + timezone.timedelta(days=1)
            )
        
        # 组装推荐结果
        return self._assemble_recommendation_results(recommendation_list)
    
    # 冷启动推荐
    def _coldstart_recommendations(self, user, tags):
        # 获取所有有效电影
        all_valid_movies = Movie.objects.filter(copyright_status='valid').order_by('-rating_count', '-average_rating')
        
        # 打印日志
        print(f'所有有效电影数量: {all_valid_movies.count()}')
        
        # 先获取热门电影作为备选
        hot_movies = list(all_valid_movies[:20])
        
        # 打印日志
        print(f'热门电影数量: {len(hot_movies)}')
        print(f'热门电影列表: {[movie.title for movie in hot_movies]}')
        
        # 如果有兴趣标签，尝试基于兴趣标签推荐
        if tags:
            # 打印日志
            print(f'兴趣标签: {tags}')
            
            # 基于兴趣标签推荐（在Python层面过滤）
            filtered_movies = []
            for movie in all_valid_movies:
                print(f'电影 {movie.title} 的类型: {movie.genres}')
                if any(tag in movie.genres for tag in tags):
                    filtered_movies.append(movie)
                    if len(filtered_movies) >= 20:
                        break
            
            # 打印日志
            print(f'匹配的电影数量: {len(filtered_movies)}')
            print(f'匹配的电影列表: {[movie.title for movie in filtered_movies]}')
            
            # 如果找到匹配的电影，使用匹配的电影；否则使用热门电影
            if filtered_movies:
                hot_movies = filtered_movies
        
        # 转换为推荐结果格式
        recommendations = []
        for movie in hot_movies:
            recommendations.append({
                'id': str(movie.id),
                'title': movie.title,
                'poster_url': movie.poster_url or '',
                'genres': movie.genres,
                'release_year': movie.release_year,
                'average_rating': movie.average_rating,
                'match_score': 0.5,  # 默认匹配度
                'recommend_reason': '基于热门电影推荐' if not tags else f'基于你的兴趣标签 {tags[0]} 推荐',
                'cache_status': 'active'
            })

        # 打印日志
        print(f'最终推荐数量: {len(recommendations)}')

        # 返回与其他推荐函数相同的格式
        return {'movies': recommendations}
    
    # 基于内容的推荐
    def _content_based_recommendation(self, user, profile):
        # 1. 获取用户喜欢的电影（评分>=8 或 收藏）
        liked_movies_behaviors = UserBehavior.objects.filter(
            user=user,
            behavior_type__in=['rate', 'collect']
        ).select_related('movie')

        liked_movies = set()
        genre_weights = {}  # 类型权重
        
        for b in liked_movies_behaviors:
            if b.behavior_type == 'rate' and b.rating < 8:
                continue
            
            liked_movies.add(b.movie.id)
            
            # 统计类型权重
            for genre in b.movie.genres:
                genre_weights[genre] = genre_weights.get(genre, 0) + 1

        # 如果没有喜欢的电影，退化为基于兴趣标签推荐
        if not liked_movies:
            if not profile.interest_tags:
                return {}
            # 初始化兴趣标签权重
            for tag in profile.interest_tags:
                genre_weights[tag] = genre_weights.get(tag, 0) + 2

        # 2. 查找候选电影（排除已看过的）
        # 优化：只查询包含用户喜欢类型的电影，减少计算量
        candidate_movies = Movie.objects.filter(
            copyright_status='valid'
        ).exclude(id__in=liked_movies)
        
        # 3. 计算相似度得分
        recommendations = {}
        for movie in candidate_movies:
            score = 0
            # 类型匹配得分
            for genre in movie.genres:
                if genre in genre_weights:
                    score += genre_weights[genre]
            
            if score > 0:
                # 归一化并加上评分权重
                # 基础分：类型匹配度 * 10
                # 附加分：电影平均分 * 0.5
                final_score = score + (float(movie.average_rating) * 0.5)
                recommendations[str(movie.id)] = final_score
        
        # 归一化分数到 0-1 之间 (可选)
        if recommendations:
            max_score = max(recommendations.values())
            for mid in recommendations:
                recommendations[mid] = round(recommendations[mid] / max_score, 4)

        return recommendations
    
    # 协同过滤推荐（Item-Based）
    def _collaborative_filtering_recommendation(self, user):
        # 1. 获取当前用户喜欢的电影
        user_liked_movies = UserBehavior.objects.filter(
            user=user,
            behavior_type__in=['rate', 'collect'],
        ).exclude(
            behavior_type='rate', rating__lt=8
        ).values_list('movie_id', flat=True)
        
        user_liked_movies = list(user_liked_movies)
        if not user_liked_movies:
            return {}

        # 2. 找到同时喜欢这些电影的其他用户
        # 优化：限制数量，避免全表扫描
        related_users = UserBehavior.objects.filter(
            movie_id__in=user_liked_movies,
            behavior_type__in=['rate', 'collect']
        ).exclude(user_id=user.id).values_list('user_id', flat=True).distinct()[:50] # 取前50个相关用户

        if not related_users:
            return {}

        # 3. 获取这些相关用户喜欢的其他电影
        candidate_behaviors = UserBehavior.objects.filter(
            user_id__in=related_users,
            behavior_type__in=['rate', 'collect']
        ).exclude(movie_id__in=user_liked_movies).values('movie_id', 'user_id', 'rating')

        # 4. 计算电影推荐分数
        # 简单Item-CF变体：电影得分 = Sum(用户相似度 * 用户对该电影的评分)
        # 这里简化为：被多少相似用户喜欢
        movie_scores = {}
        for b in candidate_behaviors:
            mid = str(b['movie_id'])
            # 基础分：1分
            # 评分加成：如果有评分，(rating-5)/5
            score = 1.0
            if b['rating']:
                 score += (float(b['rating']) - 5) / 5
            
            movie_scores[mid] = movie_scores.get(mid, 0) + score

        # 归一化
        if movie_scores:
            max_score = max(movie_scores.values())
            for mid in movie_scores:
                movie_scores[mid] = round(movie_scores[mid] / max_score, 4)
                
        return movie_scores
    
    # 融合推荐结果
    def _merge_recommendations(self, content_based_recs, collaborative_recs):
        # 简单加权融合
        merged = {}
        
        # 添加内容推荐结果
        for movie_id, score in content_based_recs.items():
            merged[movie_id] = score * 0.6
        
        # 添加协同过滤推荐结果
        for movie_id, score in collaborative_recs.items():
            if movie_id in merged:
                merged[movie_id] += score * 0.4
            else:
                merged[movie_id] = score * 0.4
        
        # 排序并返回前20个
        sorted_merged = sorted(merged.items(), key=lambda x: x[1], reverse=True)[:20]
        return dict(sorted_merged)
    
    # 组装推荐结果
    def _assemble_recommendation_results(self, recommendation_list):
        movie_ids = [uuid.UUID(movie_id) for movie_id in recommendation_list.movie_ids]
        movies = Movie.objects.filter(id__in=movie_ids)
        
        # 创建电影ID到电影对象的映射
        movie_map = {movie.id: movie for movie in movies}
        
        # 组装推荐结果
        recommendations = []
        for movie_id_str in recommendation_list.movie_ids:
            movie_id = uuid.UUID(movie_id_str)
            if movie_id in movie_map:
                movie = movie_map[movie_id]
                match_score = recommendation_list.match_scores.get(movie_id_str, 0.0)
                recommendations.append({
                    'id': str(movie.id),
                    'title': movie.title,
                    'poster_url': movie.poster_url or '',
                    'genres': movie.genres,
                    'release_year': movie.release_year,
                    'average_rating': movie.average_rating,
                    'match_score': match_score,
                    'recommend_reason': recommendation_list.recommend_reasons.get(movie_id_str, '为你推荐'),
                    'cache_status': recommendation_list.cache_status
                })
        
        return {'movies': recommendations}
    
    # 获取推荐历史
    @action(detail=False, methods=['get'], url_path='history')
    def get_recommendation_history(self, request):
        user = request.user
        page = request.query_params.get('page', 1)
        limit = request.query_params.get('limit', 10)
        
        recommendation_lists = RecommendationList.objects.filter(user=user).order_by('-generated_at')
        
        # 分页处理
        start = (int(page) - 1) * int(limit)
        end = start + int(limit)
        paginated_lists = recommendation_lists[start:end]
        
        # 组装历史记录
        history = []
        for rec_list in paginated_lists:
            history.append({
                'id': str(rec_list.id),
                'generated_at': rec_list.generated_at,
                'expires_at': rec_list.expires_at,
                'movie_count': len(rec_list.movie_ids),
                'cache_status': rec_list.cache_status
            })
        
        return Response({
            'code': 200,
            'message': '获取推荐历史成功',
            'data': {
                'history': history,
                'total': recommendation_lists.count()
            }
        })