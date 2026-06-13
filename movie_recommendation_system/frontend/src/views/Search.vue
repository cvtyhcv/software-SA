<template>
  <div class="search-container">
    <!-- 导航栏 -->
    <el-header class="search-header">
      <div class="header-content">
        <div class="logo">
          <h1>电影推荐平台</h1>
        </div>
        <div class="search-bar">
          <el-input
            v-model="searchForm.keyword"
            placeholder="搜索电影名称、导演或演员"
            prefix-icon="Search"
            clearable
            @keyup.enter="handleSearch"
          >
            <template #append>
              <el-button type="primary" @click="handleSearch">搜索</el-button>
            </template>
          </el-input>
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
                <el-dropdown-item @click="goToProfile">个人中心</el-dropdown-item>
                <el-dropdown-item divided @click="handleLogout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </el-header>
    
    <!-- 主要内容 -->
    <el-main class="search-main">
      <!-- 搜索筛选 -->
      <div class="search-filters">
        <el-card shadow="hover" class="filter-card">
          <template #header>
            <div class="filter-header">
              <h3>筛选条件</h3>
              <el-button type="text" @click="resetFilters">重置</el-button>
            </div>
          </template>
          <el-form :model="searchForm" label-width="80px" size="small">
            <el-form-item label="电影类型">
              <el-select
                v-model="searchForm.genre"
                placeholder="选择类型"
                clearable
                @change="handleSearch"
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
            <el-form-item label="年份">
              <el-slider
                v-model="searchForm.yearRange"
                range
                :min="1900"
                :max="new Date().getFullYear()"
                :marks="yearMarks"
                @change="handleSearch"
              ></el-slider>
              <div class="range-value">{{ searchForm.yearRange[0] }} - {{ searchForm.yearRange[1] }}</div>
            </el-form-item>
            <el-form-item label="评分">
              <el-slider
                v-model="searchForm.ratingRange"
                range
                :min="0"
                :max="10"
                :step="0.5"
                :marks="ratingMarks"
                @change="handleSearch"
              ></el-slider>
              <div class="range-value">{{ searchForm.ratingRange[0] }} - {{ searchForm.ratingRange[1] }}</div>
            </el-form-item>
            <el-form-item label="排序方式">
              <el-select
                v-model="searchForm.sortBy"
                placeholder="选择排序"
                clearable
                @change="handleSearch"
              >
                <el-option label="评分最高" value="rating_desc"></el-option>
                <el-option label="评分最低" value="rating_asc"></el-option>
                <el-option label="最新上映" value="year_desc"></el-option>
                <el-option label="最早上映" value="year_asc"></el-option>
                <el-option label="热门度最高" value="popularity_desc"></el-option>
              </el-select>
            </el-form-item>
          </el-form>
        </el-card>
      </div>
      
      <!-- 搜索结果 -->
      <div class="search-results">
        <div class="results-header">
          <h3>搜索结果</h3>
          <span class="results-count">共找到 {{ movies.length }} 部电影</span>
        </div>
        
        <el-skeleton :rows="12" animated v-if="loading">
          <template #template>
            <div style="display: flex; gap: 20px; margin-bottom: 20px;">
              <div style="width: 100px; margin-right: 20px;">
                <el-skeleton-item variant="image" style="width: 100px; height: 150px; border-radius: 8px;"></el-skeleton-item>
              </div>
              <div style="flex: 1;">
                <el-skeleton-item variant="text" style="width: 50%; margin-bottom: 10px;"></el-skeleton-item>
                <el-skeleton-item variant="text" style="width: 80%; margin-bottom: 10px;"></el-skeleton-item>
                <el-skeleton-item variant="text" style="width: 30%;"></el-skeleton-item>
              </div>
            </div>
          </template>
        </el-skeleton>
        
        <div v-else-if="movies.length > 0" class="movies-list">
          <div v-for="movie in movies" :key="movie.id" class="movie-item" @click="goToMovieDetail(movie.id)">
            <img
              :src="movie.poster_url ? '/api/v1/proxy/image/?url=' + encodeURIComponent(movie.poster_url) : 'https://via.placeholder.com/200x300?text=No+Image'"
              alt="电影海报"
              class="movie-poster"
            >
            <div class="movie-info">
              <h4 class="movie-title">{{ movie.title }}</h4>
              <p class="movie-synopsis">{{ movie.synopsis || '暂无简介' }}</p>
              <div class="movie-meta">
                <div class="movie-genres">
                  <el-tag v-for="genre in movie.genres" :key="genre" size="small">{{ genre }}</el-tag>
                </div>
                <div class="movie-rating">
                  <el-rate :model-value="movie.average_rating / 2" disabled show-score text-color="#ff9900" score-template="{value}"></el-rate>
                  <span class="rating-value">{{ movie.average_rating }}</span>
                </div>
                <div class="movie-year">{{ movie.release_year }}</div>
              </div>
            </div>
          </div>
        </div>
        
        <div v-else class="no-results">
          <el-empty description="暂无搜索结果">
            <template #image>
              <el-icon class="empty-icon"><Search /></el-icon>
            </template>
            <el-button type="primary" @click="resetFilters">重置搜索条件</el-button>
          </el-empty>
        </div>
        
        <!-- 分页 -->
        <div v-if="movies.length > 0" class="pagination">
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            :total="total"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          ></el-pagination>
        </div>
      </div>
    </el-main>
    
    <!-- 页脚 -->
    <el-footer class="search-footer">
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
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { ArrowDown, Search, User } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()

// 用户信息
const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || '{}'))
const loading = ref(false)
const movies = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)

// 搜索表单
const searchForm = reactive({
  keyword: '',
  genre: '',
  yearRange: [1900, new Date().getFullYear()],
  ratingRange: [0, 10],
  sortBy: 'rating_desc'
})

// 年份标记
const yearMarks = computed(() => {
  const marks = {}
  const currentYear = new Date().getFullYear()
  for (let i = 1900; i <= currentYear; i += 20) {
    marks[i] = i.toString()
  }
  marks[currentYear] = currentYear.toString()
  return marks
})

// 评分标记
const ratingMarks = computed(() => {
  const marks = {}
  for (let i = 0; i <= 10; i += 2) {
    marks[i] = i.toString()
  }
  return marks
})

// 跳转到个人中心
const goToProfile = () => {
  router.push('/profile')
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

// 处理搜索
const handleSearch = async () => {
  loading.value = true
  currentPage.value = 1
  try {
    // 使用DRF标准的搜索和筛选API端点
    const apiParams = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    
    // 添加搜索关键词（DRF SearchFilter使用'search'参数）
    if (searchForm.keyword) {
      apiParams.search = searchForm.keyword
    }
    
    // 添加类型筛选（后端使用Python层面过滤）
    if (searchForm.genre) {
      apiParams.genre = searchForm.genre
    }
    
    // 添加年份范围筛选
    apiParams.min_year = searchForm.yearRange[0]
    apiParams.max_year = searchForm.yearRange[1]
    
    // 添加评分范围筛选
    apiParams.min_rating = searchForm.ratingRange[0]
    apiParams.max_rating = searchForm.ratingRange[1]
    
    // 添加排序
    switch (searchForm.sortBy) {
      case 'rating_desc':
        apiParams.ordering = '-average_rating'
        break
      case 'rating_asc':
        apiParams.ordering = 'average_rating'
        break
      case 'year_desc':
        apiParams.ordering = '-release_year'
        break
      case 'year_asc':
        apiParams.ordering = 'release_year'
        break
      case 'popularity_desc':
        apiParams.ordering = '-rating_count'
        break
      default:
        apiParams.ordering = '-average_rating'
    }
    
    const response = await axios.get('/api/v1/movies/', { params: apiParams })
    // 处理DRF分页器可能包装的响应数据
    let responseData = response.data
    
    // 检查是否有分页器包装的结构
    if (response.data.results && typeof response.data.results === 'object') {
      responseData = response.data.results
    }
    
    if (responseData.code === 200) {
      movies.value = responseData.data.movies || []
      total.value = responseData.data.total || 0
    } else {
      ElMessage.error(responseData.message || '搜索失败')
    }
  } catch (error) {
    console.error('搜索错误:', error)
    ElMessage.error('搜索失败，请检查网络')
  } finally {
    loading.value = false
  }
}

// 重置筛选条件
const resetFilters = () => {
  searchForm.keyword = ''
  searchForm.genre = ''
  searchForm.yearRange = [1900, new Date().getFullYear()]
  searchForm.ratingRange = [0, 10]
  searchForm.sortBy = 'rating_desc'
  handleSearch()
}

// 处理分页大小变化
const handleSizeChange = (newSize) => {
  pageSize.value = newSize
  handleSearch()
}

// 处理当前页码变化
const handleCurrentChange = (newPage) => {
  currentPage.value = newPage
  handleSearch()
}

// 组件挂载时获取数据
onMounted(() => {
  // 检查路由参数是否有搜索类型
  if (route.query.type === 'hot') {
    // 热门电影
    searchForm.sortBy = 'popularity_desc'
  }
  handleSearch()
})
</script>

<style scoped>
.search-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.search-header {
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

.search-bar {
  flex: 1;
  max-width: 500px;
  margin: 0 40px;
}

.search-bar .el-input {
  width: 100%;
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

.search-main {
  display: flex;
  gap: 20px;
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  width: 100%;
  flex: 1;
}

.search-filters {
  width: 300px;
  flex-shrink: 0;
}

.filter-card {
  height: fit-content;
}

.filter-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: bold;
}

.search-results {
  flex: 1;
}

.results-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.results-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: bold;
}

.results-count {
  color: #909399;
  font-size: 14px;
}

.movies-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.movie-item {
  display: flex;
  background-color: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  cursor: pointer;
  overflow: hidden;
  transition: transform 0.3s, box-shadow 0.3s;
}

.movie-item:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
}

.movie-poster {
  width: 150px;
  height: 225px;
  object-fit: cover;
}

.movie-info {
  flex: 1;
  padding: 20px;
  display: flex;
  flex-direction: column;
}

.movie-title {
  margin: 0 0 10px;
  font-size: 20px;
  font-weight: bold;
  color: #333;
}

.movie-synopsis {
  margin: 0 0 15px;
  font-size: 14px;
  color: #666;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.movie-meta {
  margin-top: auto;
}

.movie-genres {
  margin-bottom: 10px;
}

.movie-genres .el-tag {
  margin-right: 8px;
  margin-bottom: 8px;
}

.movie-rating {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.rating-value {
  margin-left: 8px;
  font-size: 14px;
  color: #666;
}

.movie-year {
  font-size: 14px;
  color: #909399;
}

.no-results {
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

.search-footer {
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

.range-value {
  text-align: center;
  margin-top: 5px;
  font-size: 12px;
  color: #909399;
}
</style>