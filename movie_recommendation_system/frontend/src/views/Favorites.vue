<template>
  <div class="favorites-container">
    <!-- 导航栏 -->
    <el-header class="favorites-header">
      <div class="header-content">
        <div class="logo">
          <h1>电影推荐平台</h1>
        </div>
        <div class="header-nav">
          <el-menu :default-active="activeIndex" class="favorites-nav" mode="horizontal" background-color="#409eff" text-color="#fff" active-text-color="#ffd04b" @select="handleMenuSelect">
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
        </div>
        <div class="header-user">
          <el-dropdown>
            <span class="user-info">
              <el-avatar :size="32" :src="userInfo.avatar || ''">{{ userInfo.username?.charAt(0) || 'U' }}</el-avatar>
              <span class="username">{{ userInfo.username || '用户' }}</span>
              <el-icon class="el-icon--right"><arrow-down /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="handleLogout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </el-header>
    
    <!-- 主要内容 -->
    <el-main class="favorites-main">
      <div class="favorites-content">
        <div class="favorites-header-section">
          <h2>我的收藏</h2>
          <div class="favorites-count">共收藏 {{ favorites.length }} 部电影</div>
        </div>
        
        <!-- 筛选条件 -->
        <div class="filter-section">
          <el-card shadow="hover" class="filter-card">
            <el-form :model="filterForm" label-width="80px" inline>
              <el-form-item label="电影类型">
                <el-select
                  v-model="filterForm.genre"
                  placeholder="选择类型"
                  clearable
                  @change="handleFilter"
                >
                  <el-option label="动作" value="动作"></el-option>
                  <el-option label="喜剧" value="喜剧"></el-option>
                  <el-option label="爱情" value="爱情"></el-option>
                  <el-option label="科幻" value="科幻"></el-option>
                  <el-option label="恐怖" value="恐怖"></el-option>
                  <el-option label="剧情" value="剧情"></el-option>
                  <el-option label="悬疑" value="悬疑"></el-option>
                  <el-option label="动画" value="动画"></el-option>
                </el-select>
              </el-form-item>
              <el-form-item label="排序">
                <el-select
                  v-model="filterForm.sortBy"
                  placeholder="选择排序"
                  clearable
                  @change="handleFilter"
                >
                  <el-option label="收藏时间(最近)" value="date_desc"></el-option>
                  <el-option label="收藏时间(最远)" value="date_asc"></el-option>
                  <el-option label="评分最高" value="rating_desc"></el-option>
                  <el-option label="评分最低" value="rating_asc"></el-option>
                </el-select>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="handleFilter">筛选</el-button>
                <el-button @click="resetFilter">重置</el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </div>
        
        <!-- 收藏列表 -->
        <div class="favorites-list-section">
          <el-skeleton :rows="9" animated v-if="loading">
            <template #template>
              <div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 20px;">
                <div v-for="i in 9" :key="i" style="height: 350px;">
                  <el-skeleton-item variant="image" style="width: 100%; height: 270px; border-radius: 8px; margin-bottom: 10px;"></el-skeleton-item>
                  <el-skeleton-item variant="text" style="width: 80%; margin-bottom: 10px;"></el-skeleton-item>
                  <el-skeleton-item variant="text" style="width: 60%;"></el-skeleton-item>
                </div>
              </div>
            </template>
          </el-skeleton>
          
          <div v-else-if="favorites.length > 0" class="favorites-grid">
            <el-card
              v-for="item in favorites"
              :key="item.movie.id"
              class="favorite-card"
              shadow="hover"
            >
              <div class="favorite-card-content">
                <div class="poster-container" @click="goToMovieDetail(item.movie.id)">
                  <img
                    :src="item.movie.poster_url ? '/api/v1/proxy/image/?url=' + encodeURIComponent(item.movie.poster_url) : 'https://via.placeholder.com/200x300?text=No+Image'"
                    alt="电影海报"
                    class="movie-poster"
                  >
                  <div class="favorite-badge" @click.stop="removeFavorite(item.id)">
                    <el-icon class="favorite-icon"><Collection /></el-icon>
                  </div>
                </div>
                <div class="movie-title" @click="goToMovieDetail(item.movie.id)">{{ item.movie.title }}</div>
                <div class="movie-info">
                  <div class="movie-genres">
                    <el-tag v-for="genre in item.movie.genres.slice(0, 2)" :key="genre" size="small">{{ genre }}</el-tag>
                  </div>
                  <div class="movie-rating">
                    <el-rate :model-value="item.movie.average_rating / 2" disabled show-score text-color="#ff9900" score-template="{value}"></el-rate>
                    <span class="rating-value">{{ item.movie.average_rating }}</span>
                  </div>
                  <div class="movie-year">{{ item.movie.release_year }}</div>
                </div>
                <div class="favorite-info">
                  <el-icon class="favorite-time-icon"><Clock /></el-icon>
                  <span class="favorite-time">收藏于 {{ item.collect_time }}</span>
                </div>
              </div>
            </el-card>
          </div>
          
          <div v-else class="no-favorites">
            <el-empty description="暂无收藏电影">
              <template #image>
                <el-icon class="empty-icon"><Collection /></el-icon>
              </template>
              <el-button type="primary" @click="$router.push('/home')">去首页看看</el-button>
            </el-empty>
          </div>
          
          <!-- 分页 -->
          <div v-if="favorites.length > 0" class="pagination">
            <el-pagination
              v-model:current-page="currentPage"
              v-model:page-size="pageSize"
              :page-sizes="[12, 24, 48, 96]"
              layout="total, sizes, prev, pager, next, jumper"
              :total="total"
              @size-change="handleSizeChange"
              @current-change="handleCurrentChange"
            ></el-pagination>
          </div>
        </div>
      </div>
    </el-main>
    
    <!-- 页脚 -->
    <el-footer class="favorites-footer">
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
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { House, Search, Clock, Collection, User, ArrowDown } from '@element-plus/icons-vue'

const router = useRouter()

// 用户信息
const userInfo = ref(JSON.parse((typeof localStorage !== 'undefined' ? localStorage.getItem('userInfo') : null) || '{}'))
const activeIndex = ref('favorites')
const loading = ref(false)
const favorites = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(24)

// 筛选表单
const filterForm = reactive({
  genre: '',
  sortBy: 'date_desc'
})

// 跳转到电影详情
const goToMovieDetail = (movieId) => {
  router.push(`/movie/${movieId}`)
}

// 处理菜单选择
const handleMenuSelect = (index) => {
  switch (index) {
    case 'home':
      router.push('/home')
      break
    case 'search':
      router.push('/search')
      break
    case 'history':
      router.push('/history')
      break
    case 'favorites':
      router.push('/favorites')
      break
    case 'profile':
      router.push('/profile')
      break
    default:
      break
  }
}

// 退出登录
const handleLogout = () => {
  if (typeof localStorage !== 'undefined') {
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
  }
  axios.defaults.headers.common['Authorization'] = ''
  ElMessage.success('退出登录成功')
  router.push('/login')
}

// 获取收藏列表
const getFavorites = async () => {
  loading.value = true
  try {
    // 检查token是否存在
    const token = typeof localStorage !== 'undefined' ? localStorage.getItem('token') : null
    console.log('当前token:', token)
    console.log('axios默认headers:', axios.defaults.headers.common)
    
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      sort_by: filterForm.sortBy
    }
    
    // 添加类型筛选
    if (filterForm.genre) {
      params.genre = filterForm.genre
    }
    
    // 手动设置headers，确保token被添加
    const headers = token ? { Authorization: `Bearer ${token}` } : {}
    const response = await axios.get('/api/v1/behaviors/favorites/', { params, headers })
    if (response.data.code === 200) {
      favorites.value = response.data.data.favorites
      total.value = response.data.data.total
    } else {
      ElMessage.error(response.data.message || '获取收藏列表失败')
    }
  } catch (error) {
    console.error('获取收藏列表错误:', error)
    ElMessage.error('获取收藏列表失败，请检查网络')
  } finally {
    loading.value = false
  }
}

// 处理筛选
const handleFilter = () => {
  currentPage.value = 1
  getFavorites()
}

// 重置筛选
const resetFilter = () => {
  filterForm.genre = ''
  filterForm.sortBy = 'date_desc'
  handleFilter()
}

// 取消收藏
const removeFavorite = async (favoriteId) => {
  try {
    const response = await axios.delete(`/api/v1/behaviors/favorites/${favoriteId}/`)
    if (response.data.code === 200) {
      // 从列表中移除该项
      favorites.value = favorites.value.filter(item => item.id !== favoriteId)
      total.value--
      ElMessage.success('取消收藏成功')
    } else {
      ElMessage.error(response.data.message || '取消收藏失败')
    }
  } catch (error) {
    console.error('取消收藏错误:', error)
    ElMessage.error('取消收藏失败，请检查网络')
  }
}

// 处理分页大小变化
const handleSizeChange = (newSize) => {
  pageSize.value = newSize
  getFavorites()
}

// 处理当前页码变化
const handleCurrentChange = (newPage) => {
  currentPage.value = newPage
  getFavorites()
}

// 组件挂载时获取数据
onMounted(() => {
  // 确保页面刷新后token仍然有效
  const token = typeof localStorage !== 'undefined' ? localStorage.getItem('token') : null
  if (token && !axios.defaults.headers.common['Authorization']) {
    axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
  }
  getFavorites()
})
</script>

<style scoped>
.favorites-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.favorites-header {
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

.header-nav {
  flex: 1;
  max-width: 600px;
  margin: 0 40px;
}

.favorites-nav {
  background-color: transparent;
  border-bottom: none;
}

.favorites-nav .el-menu-item {
  color: #fff;
}

.favorites-nav .el-menu-item.is-active {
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

.favorites-main {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  width: 100%;
  flex: 1;
}

.favorites-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.favorites-header-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.favorites-header-section h2 {
  margin: 0;
  font-size: 24px;
  font-weight: bold;
  color: #333;
}

.favorites-count {
  color: #909399;
  font-size: 14px;
}

.filter-section {
  margin-bottom: 20px;
}

.filter-card {
  margin-bottom: 0;
}

.favorites-list-section {
  flex: 1;
}

.favorites-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 20px;
}

.favorite-card {
  cursor: pointer;
  transition: transform 0.3s, box-shadow 0.3s;
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
}

.favorite-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
}

.favorite-card-content {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.poster-container {
  position: relative;
  overflow: hidden;
  border-radius: 8px 8px 0 0;
}

.movie-poster {
  width: 100%;
  height: 270px;
  object-fit: cover;
  transition: transform 0.3s;
  cursor: pointer;
}

.poster-container:hover .movie-poster {
  transform: scale(1.05);
}

.favorite-badge {
  position: absolute;
  top: 10px;
  right: 10px;
  width: 40px;
  height: 40px;
  background-color: rgba(255, 77, 79, 0.9);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s;
  z-index: 10;
}

.favorite-badge:hover {
  background-color: rgba(255, 77, 79, 1);
  transform: scale(1.1);
}

.favorite-icon {
  font-size: 20px;
  color: #fff;
}

.movie-title {
  font-size: 16px;
  font-weight: bold;
  margin: 10px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  cursor: pointer;
  transition: color 0.3s;
}

.movie-title:hover {
  color: #409eff;
}

.movie-info {
  margin-top: auto;
  padding: 10px 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.movie-genres {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.movie-genres .el-tag {
  margin-bottom: 4px;
}

.movie-rating {
  display: flex;
  align-items: center;
  gap: 10px;
}

.rating-value {
  font-size: 14px;
  color: #666;
}

.movie-year {
  font-size: 14px;
  color: #909399;
}

.favorite-info {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid #e4e7ed;
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  color: #909399;
}

.favorite-time-icon {
  font-size: 14px;
}

.no-favorites {
  text-align: center;
  padding: 60px 0;
}

.empty-icon {
  font-size: 64px;
  color: #909399;
}

.pagination {
  margin-top: 30px;
  text-align: center;
}

.favorites-footer {
  background-color: #f5f7fa;
  color: #606266;
  padding: 30px 0;
  border-top: 1px solid #e4e7ed;
  margin-top: auto;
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
</style>