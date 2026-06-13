<template>
  <div class="home-container">
    <!-- 导航栏 -->
    <el-header class="home-header">
      <div class="header-content">
        <div class="logo">
          <h1>电影推荐平台</h1>
        </div>
        <el-menu :default-active="activeIndex" class="home-nav" mode="horizontal" background-color="#409eff" text-color="#fff" active-text-color="#ffd04b" @select="handleMenuSelect">
          <el-menu-item index="home">
            <template #icon>
              <el-icon><House /></el-icon>
            </template>
            首页
          </el-menu-item>
          <el-menu-item index="search">
            <template #icon>
              <el-icon><Search /></el-icon>
            </template>
            搜索
          </el-menu-item>
          <el-menu-item index="ranking">
            <template #icon>
              <el-icon><Star /></el-icon>
            </template>
            排行榜
          </el-menu-item>
          <el-menu-item index="history">
            <template #icon>
              <el-icon><Clock /></el-icon>
            </template>
            历史记录
          </el-menu-item>
          <el-menu-item index="favorites">
            <template #icon>
              <el-icon><Collection /></el-icon>
            </template>
            我的收藏
          </el-menu-item>
          <el-menu-item index="profile">
            <template #icon>
              <el-icon><User /></el-icon>
            </template>
            个人中心
          </el-menu-item>
        </el-menu>
        <div class="header-user">
          <el-dropdown>
            <span class="user-info">
              <el-avatar :size="32" :src="userInfo.avatar || ''">{{ userInfo.username?.charAt(0) || 'U' }}</el-avatar>
              <span class="username">{{ userInfo.username || '用户' }}</span>
              <el-icon class="el-icon--right"><arrow-down /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="goToProfile">个人中心</el-dropdown-item>
                <el-dropdown-item divided @click="handleLogout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </el-header>
    
    <!-- 主要内容 -->
    <el-main class="home-main">
      <!-- 个性化推荐 -->
      <section class="recommendation-section">
        <div class="section-header">
          <h2>为您推荐</h2>
          <el-button type="primary" size="small" @click="refreshRecommendations">
            <el-icon><Refresh /></el-icon>
            刷新推荐
          </el-button>
        </div>
        <el-skeleton :rows="6" animated v-if="loadingRecommendations">
          <template #template>
            <div style="display: flex; flex-wrap: wrap; gap: 20px;">
              <div v-for="i in 6" :key="i" style="width: calc(16.666% - 17px);">
                <el-skeleton-item variant="image" style="width: 100%; height: 240px; border-radius: 8px;"></el-skeleton-item>
                <div style="margin-top: 10px;">
                  <el-skeleton-item variant="text" style="width: 80%;"></el-skeleton-item>
                  <el-skeleton-item variant="text" style="width: 60%; margin-top: 10px;"></el-skeleton-item>
                </div>
              </div>
            </div>
          </template>
        </el-skeleton>
        <div v-else-if="recommendations.length > 0" class="movie-grid">
          <el-card
            v-for="movie in recommendations"
            :key="movie.id"
            class="movie-card"
            shadow="hover"
            @click="goToMovieDetail(movie.id)"
          >
            <div class="movie-card-content">
              <img
                :src="movie.poster_url ? '/api/v1/proxy/image/?url=' + encodeURIComponent(movie.poster_url) : 'https://via.placeholder.com/200x300?text=No+Image'"
                alt="电影海报"
                class="movie-poster"
              >
              <div class="movie-title">{{ movie.title }}</div>
              <div class="movie-info">
                <div class="movie-genres">
                  <el-tag v-for="genre in movie.genres.slice(0, 2)" :key="genre" size="small">{{ genre }}</el-tag>
                </div>
                <div class="movie-rating">
                  <el-rate :model-value="movie.average_rating / 2" disabled show-score text-color="#ff9900" score-template="{value}"></el-rate>
                  <span class="rating-value">{{ movie.average_rating }}</span>
                </div>
                <div class="movie-year">{{ movie.release_year }}</div>
              </div>
              <div class="match-score">
                <span>匹配度: {{ (movie.match_score * 100).toFixed(1) }}%</span>
              </div>
              <div class="recommend-reason">
                <span>{{ movie.recommend_reason }}</span>
              </div>
            </div>
          </el-card>
        </div>
        <div v-else class="no-recommendations">
          <el-empty description="暂无推荐内容">
            <template #image>
              <el-icon class="empty-icon"><InfoFilled /></el-icon>
            </template>
            <el-button type="primary" @click="refreshRecommendations">获取推荐</el-button>
          </el-empty>
        </div>
      </section>
      
      <!-- 热门电影 -->
      <section class="hot-movies-section">
        <div class="section-header">
          <h2>热门电影</h2>
          <el-button type="primary" size="small" @click="viewAllHotMovies">查看全部</el-button>
        </div>
        <el-carousel height="400px" indicator-position="outside" :interval="5000">
          <el-carousel-item v-for="(movie, index) in hotMovies" :key="index">
            <div class="carousel-item" @click="goToMovieDetail(movie.id)">
              <img
                :src="movie.poster_url ? '/api/v1/proxy/image/?url=' + encodeURIComponent(movie.poster_url) : 'https://via.placeholder.com/800x400?text=No+Image'"
                alt="电影海报"
                class="carousel-poster"
              >
              <div class="carousel-overlay">
                <div class="carousel-info">
                  <h3>{{ movie.title }}</h3>
                  <p class="carousel-synopsis">{{ movie.synopsis || '暂无简介' }}</p>
                  <div class="carousel-meta">
                    <span class="carousel-year">{{ movie.release_year }}</span>
                    <span class="carousel-genres">{{ movie.genres.join('/') }}</span>
                    <div class="carousel-rating">
                      <el-rate :model-value="movie.average_rating / 2" disabled show-score text-color="#ff9900" score-template="{value}"></el-rate>
                      <span class="carousel-rating-value">{{ movie.average_rating }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-carousel-item>
        </el-carousel>
      </section>
      
      <!-- 分类电影 -->
      <section class="category-section">
        <div class="section-header">
          <h2>按分类浏览</h2>
        </div>
        <el-tabs v-model="activeCategory" class="category-tabs">
          <el-tab-pane v-for="category in categories" :key="category" :label="category" :name="category">
            <div class="category-movies">
              <el-card
                v-for="movie in categoryMovies[category] || []"
                :key="movie.id"
                class="category-movie-card"
                shadow="hover"
                @click="goToMovieDetail(movie.id)"
              >
                <img
                  :src="movie.poster_url ? '/api/v1/proxy/image/?url=' + encodeURIComponent(movie.poster_url) : 'https://via.placeholder.com/200x300?text=No+Image'"
                  alt="电影海报"
                  class="category-movie-poster"
                >
                <div class="category-movie-info">
                  <h4>{{ movie.title }}</h4>
                  <div class="category-movie-rating">
                    <el-rate :model-value="movie.average_rating / 2" disabled text-color="#ff9900"></el-rate>
                    <span>{{ movie.average_rating }}</span>
                  </div>
                  <p class="category-movie-year">{{ movie.release_year }}</p>
                </div>
              </el-card>
            </div>
          </el-tab-pane>
        </el-tabs>
      </section>
    </el-main>
    
    <!-- 页脚 -->
    <el-footer class="home-footer">
      <div class="footer-content">
        <div class="footer-info">
          <h3>智能媒体内容推荐与生成平台</h3>
          <p>为您提供个性化的电影推荐服务</p>
        </div>
        <div class="footer-links">
          <el-link type="primary">关于我们</el-link>
          <el-link type="primary">联系方式</el-link>
          <el-link type="primary">隐私政策</el-link>
          <el-link type="primary">服务条款</el-link>
        </div>
        <div class="footer-copyright">
          <p>&copy; 2025 电影推荐平台. All rights reserved.</p>
        </div>
      </div>
    </el-footer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { House, Search, Star, Clock, Collection, User, Refresh, ArrowDown, InfoFilled } from '@element-plus/icons-vue'

const router = useRouter()

// 用户信息
const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || '{}'))
const activeIndex = ref('home')
const loadingRecommendations = ref(true)
const recommendations = ref([])
const hotMovies = ref([])
const categories = ref(['动作', '喜剧', '爱情', '科幻', '恐怖', '剧情', '悬疑', '动画'])
const activeCategory = ref('动作')
const categoryMovies = ref({})

// 跳转到搜索页面
const goToSearch = () => {
  router.push('/search')
}

// 跳转到历史记录
const goToHistory = () => {
  router.push('/history')
}

// 跳转到我的收藏
const goToFavorites = () => {
  router.push('/favorites')
}

// 跳转到个人中心
const goToProfile = () => {
  router.push('/profile')
}

// 跳转到排行榜
const goToRanking = () => {
  // 目前没有专门的排行榜页面，可以跳转到热门电影的搜索结果页面
  router.push('/search?type=hot')
}

// 处理菜单选择
const handleMenuSelect = (index) => {
  switch (index) {
    case 'home':
      router.push('/home')
      break
    case 'search':
      goToSearch()
      break
    case 'ranking':
      goToRanking()
      break
    case 'history':
      goToHistory()
      break
    case 'favorites':
      goToFavorites()
      break
    case 'profile':
      goToProfile()
      break
    default:
      break
  }
}

// 跳转到电影详情
const goToMovieDetail = (movieId) => {
  router.push(`/movie/${movieId}`)
}

// 退出登录
const handleLogout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('userInfo')
  axios.defaults.headers.common['Authorization'] = ''
  ElMessage.success('退出登录成功')
  router.push('/login')
}

// 获取个性化推荐
const getRecommendations = async (retryCount = 0) => {
    loadingRecommendations.value = true
    try {
      console.log('开始获取个性化推荐...')
      const response = await axios.get('/api/v1/recommendations/personalized/')
      console.log('获取推荐成功，响应:', response.data)
      if (response.data.code === 200) {
        recommendations.value = response.data.data.movies || []
        console.log('推荐数量:', recommendations.value.length)
        // 检查第一个推荐电影的数据结构
        if (recommendations.value.length > 0) {
          console.log('第一个推荐电影的数据:', recommendations.value[0])
          console.log('第一个推荐电影的poster_url:', recommendations.value[0].poster_url)
        }
      } else {
        console.error('获取推荐失败，响应:', response.data)
        ElMessage.error(response.data.message || '获取推荐失败')
      }
    } catch (error) {
      console.error('获取推荐网络错误:', error)
      console.error('错误详情:', error.response || error.message || error)
      
      // 添加重试机制
      if (retryCount < 2) {
        console.log(`重试获取推荐 (${retryCount + 1}/2)...`)
        await new Promise(resolve => setTimeout(resolve, 1000)) // 等待1秒后重试
        return getRecommendations(retryCount + 1)
      }
      
      ElMessage.error('获取推荐失败，请检查网络或稍后重试')
    } finally {
      loadingRecommendations.value = false
    }
  }

// 刷新推荐
const refreshRecommendations = async () => {
  try {
    const response = await axios.post('/api/v1/recommendations/refresh/')
    if (response.data.code === 200) {
      recommendations.value = response.data.data.movies || []
      ElMessage.success('推荐已刷新')
    } else {
      ElMessage.error(response.data.message || '刷新推荐失败')
    }
  } catch (error) {
    console.error('刷新推荐错误:', error)
    ElMessage.error('刷新推荐失败，请检查网络')
  }
}

// 获取热门电影
const getHotMovies = async () => {
  try {
    const response = await axios.get('/api/v1/movies/hot?limit=5')
    if (response.data.code === 200) {
      hotMovies.value = response.data.data.movies || []
    } else {
      ElMessage.error(response.data.message || '获取热门电影失败')
    }
  } catch (error) {
    console.error('获取热门电影错误:', error)
  }
}

// 获取分类电影
const getCategoryMovies = async (category) => {
  try {
    console.log(`开始获取${category}分类电影...`)
    const response = await axios.get(`/api/v1/movies/genre/${category}?limit=10`)
    console.log(`${category}分类电影响应:`, response)
    console.log(`${category}分类电影响应数据:`, response.data)
    
    if (response.data.code === 200) {
      categoryMovies.value[category] = response.data.data.movies || []
      console.log(`${category}分类电影数量:`, categoryMovies.value[category].length)
      console.log(`${category}分类电影列表:`, categoryMovies.value[category])
    } else {
      console.error(`${category}分类电影获取失败:`, response.data)
    }
  } catch (error) {
    console.error(`获取${category}电影网络错误:`, error)
    console.error(`错误详情:`, error.response || error.message || error)
  }
}

// 查看全部热门电影
const viewAllHotMovies = () => {
  router.push('/search?type=hot')
}

// 组件挂载时获取数据
onMounted(() => {
  getRecommendations()
  getHotMovies()
  // 获取所有分类电影
  categories.value.forEach(category => {
    getCategoryMovies(category)
  })
})
</script>

<style scoped>
.home-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.home-header {
  background-color: #409eff;
  color: #fff;
  padding: 0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  z-index: 100;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  width: 100%;
}

.logo h1 {
  margin: 0;
  font-size: 20px;
  font-weight: bold;
}

.home-nav {
  flex: 1;
  justify-content: center;
  background-color: transparent;
  border-bottom: none;
}

.home-nav .el-menu-item {
  color: #fff;
}

.home-nav .el-menu-item.is-active {
  color: #ffd04b;
}

.header-user {
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 20px;
  transition: background-color 0.3s;
}

.user-info:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.username {
  margin-left: 8px;
  margin-right: 4px;
  font-size: 14px;
}

.home-main {
  flex: 1;
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  width: 100%;
}

/* 推荐区域 */
.recommendation-section {
  margin-bottom: 30px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h2 {
  margin: 0;
  font-size: 20px;
  font-weight: bold;
  color: #333;
}

.movie-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 20px;
}

.movie-card {
  cursor: pointer;
  transition: transform 0.3s, box-shadow 0.3s;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.movie-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
}

.movie-poster {
  width: 100%;
  height: 270px;
  object-fit: cover;
  border-radius: 8px 8px 0 0;
}

.movie-title {
  font-size: 16px;
  font-weight: bold;
  margin: 10px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.movie-info {
  margin-top: auto;
  padding: 10px 0;
}

.movie-genres {
  margin-bottom: 8px;
}

.movie-genres .el-tag {
  margin-right: 4px;
  margin-bottom: 4px;
}

.movie-rating {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}

.rating-value {
  margin-left: 8px;
  font-size: 14px;
  color: #666;
}

.movie-year {
  font-size: 14px;
  color: #999;
}

.match-score {
  margin-top: 8px;
  padding: 4px 8px;
  background-color: #f0f9eb;
  color: #67c23a;
  font-size: 12px;
  border-radius: 4px;
  align-self: flex-start;
}

.recommend-reason {
  margin-top: 8px;
  font-size: 12px;
  color: #666;
  line-height: 1.4;
}

.no-recommendations {
  text-align: center;
  padding: 60px 0;
}

.empty-icon {
  font-size: 64px;
  color: #909399;
}

/* 热门电影区域 */
.hot-movies-section {
  margin-bottom: 30px;
}

.carousel-item {
  position: relative;
  width: 100%;
  height: 100%;
  cursor: pointer;
  overflow: hidden;
  border-radius: 8px;
}

.carousel-poster {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s;
}

.carousel-item:hover .carousel-poster {
  transform: scale(1.05);
}

.carousel-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.8), transparent);
  padding: 40px 30px 20px;
  color: #fff;
}

.carousel-info h3 {
  margin: 0 0 10px;
  font-size: 24px;
  font-weight: bold;
}

.carousel-synopsis {
  margin: 0 0 15px;
  font-size: 14px;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.carousel-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 15px;
}

.carousel-year {
  font-size: 14px;
  background-color: rgba(255, 255, 255, 0.2);
  padding: 4px 8px;
  border-radius: 4px;
}

.carousel-genres {
  font-size: 14px;
  background-color: rgba(255, 255, 255, 0.2);
  padding: 4px 8px;
  border-radius: 4px;
}

.carousel-rating {
  display: flex;
  align-items: center;
}

.carousel-rating-value {
  margin-left: 8px;
  font-size: 14px;
  font-weight: bold;
}

/* 分类电影区域 */
.category-section {
  margin-bottom: 30px;
}

.category-tabs {
  background-color: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.category-movies {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  padding: 20px;
}

.category-movie-card {
  display: flex;
  width: calc(25% - 15px);
  cursor: pointer;
  transition: transform 0.3s, box-shadow 0.3s;
  overflow: hidden;
}

.category-movie-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
}

.category-movie-poster {
  width: 100px;
  height: 150px;
  object-fit: cover;
}

.category-movie-info {
  flex: 1;
  padding: 10px;
  display: flex;
  flex-direction: column;
}

.category-movie-info h4 {
  margin: 0 0 8px;
  font-size: 16px;
  font-weight: bold;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.category-movie-rating {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}

.category-movie-rating span {
  margin-left: 8px;
  font-size: 14px;
  color: #666;
}

.category-movie-year {
  font-size: 12px;
  color: #999;
  margin-top: auto;
}

/* 页脚 */
.home-footer {
  background-color: #f5f7fa;
  color: #606266;
  padding: 30px 0;
  border-top: 1px solid #e4e7ed;
}

.footer-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  text-align: center;
}

.footer-info h3 {
  margin: 0 0 10px;
  font-size: 18px;
  font-weight: bold;
}

.footer-info p {
  margin: 0 0 20px;
  font-size: 14px;
  color: #909399;
}

.footer-links {
  margin-bottom: 20px;
}

.footer-links .el-link {
  margin: 0 15px;
}

.footer-copyright p {
  margin: 0;
  font-size: 12px;
  color: #c0c4cc;
}

/* 加载状态 */
.loading-recommendations {
  text-align: center;
  padding: 40px 0;
}
</style>