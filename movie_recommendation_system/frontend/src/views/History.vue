<template>
  <div class="history-container">
    <!-- 导航栏 -->
    <el-header class="history-header">
      <div class="header-content">
        <div class="logo">
          <h1>电影推荐平台</h1>
        </div>
        <div class="header-nav">
          <el-menu :default-active="activeIndex" class="history-nav" mode="horizontal" background-color="#409eff" text-color="#fff" active-text-color="#ffd04b" @select="handleMenuSelect">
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
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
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
    <el-main class="history-main">
      <div class="history-content">
        <div class="history-header-section">
          <h2>我的观看历史</h2>
          <div class="history-actions">
            <el-button type="danger" @click="clearHistory" :loading="clearing">
              <template #icon>
                <el-icon><Delete /></el-icon>
              </template>
              清空历史记录
            </el-button>
          </div>
        </div>
        
        <!-- 筛选条件 -->
        <div class="filter-section">
          <el-card shadow="hover" class="filter-card">
            <el-form :model="filterForm" label-width="80px" inline>
              <el-form-item label="日期范围">
                <el-date-picker
                  v-model="filterForm.dateRange"
                  type="daterange"
                  range-separator="至"
                  start-placeholder="开始日期"
                  end-placeholder="结束日期"
                  format="YYYY-MM-DD"
                  value-format="YYYY-MM-DD"
                  @change="handleFilter"
                ></el-date-picker>
              </el-form-item>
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
                  <el-option label="最近观看" value="date_desc"></el-option>
                  <el-option label="最远观看" value="date_asc"></el-option>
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
        
        <!-- 历史记录列表 -->
        <div class="history-list-section">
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
          
          <div v-else-if="histories.length > 0" class="history-list">
            <div v-for="item in histories" :key="item.id" class="history-item">
              <img
                :src="item.movie.poster_url ? '/api/v1/proxy/image/?url=' + encodeURIComponent(item.movie.poster_url) : 'https://via.placeholder.com/200x300?text=No+Image'"
                alt="电影海报"
                class="movie-poster"
                @click="goToMovieDetail(item.movie.id)"
              >
              <div class="movie-info">
                <div class="movie-header">
                  <h4 class="movie-title" @click="goToMovieDetail(item.movie.id)">{{ item.movie.title }}</h4>
                  <el-button
                    type="text"
                    size="small"
                    @click.stop="removeHistoryItem(item.id)"
                    class="remove-button"
                  >
                    <template #icon>
                      <el-icon><Delete /></el-icon>
                    </template>
                    删除
                  </el-button>
                </div>
                <div class="movie-meta">
                  <div class="movie-genres">
                    <el-tag v-for="genre in item.movie.genres" :key="genre" size="small">{{ genre }}</el-tag>
                  </div>
                  <div class="movie-rating">
                    <el-rate :model-value="item.movie.average_rating / 2" disabled show-score text-color="#ff9900" score-template="{value}"></el-rate>
                    <span class="rating-value">{{ item.movie.average_rating }}</span>
                  </div>
                </div>
                <div class="watch-info">
                  <el-icon class="watch-icon"><Clock /></el-icon>
                  <span class="watch-time">{{ item.watch_time }}</span>
                </div>
                <div class="watch-progress" v-if="item.watch_progress > 0">
                  <el-progress :percentage="item.watch_progress" :format="progressFormat"></el-progress>
                  <span class="progress-text">{{ formatDuration(item.watch_duration) }} / {{ formatDuration(item.movie.duration) }}</span>
                </div>
              </div>
            </div>
          </div>
          
          <div v-else class="no-histories">
            <el-empty description="暂无观看历史">
              <template #image>
                <el-icon class="empty-icon"><Clock /></el-icon>
              </template>
              <el-button type="primary" @click="$router.push('/home')">去首页看看</el-button>
            </el-empty>
          </div>
          
          <!-- 分页 -->
          <div v-if="histories.length > 0" class="pagination">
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
      </div>
    </el-main>
    
    <!-- 页脚 -->
    <el-footer class="history-footer">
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
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'
import { House, Search, Clock, Collection, User, ArrowDown, Delete } from '@element-plus/icons-vue'

const router = useRouter()

// 用户信息
const userInfo = ref(JSON.parse(typeof localStorage !== 'undefined' ? localStorage.getItem('userInfo') || '{}' : '{}'))
const activeIndex = ref('history')
const loading = ref(false)
const clearing = ref(false)
const histories = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)

// 筛选表单
const filterForm = reactive({
  dateRange: null,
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

// 获取历史记录
const getHistories = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      sort_by: filterForm.sortBy
    }
    
    // 添加日期范围筛选
    if (filterForm.dateRange && filterForm.dateRange.length === 2) {
      params.start_date = filterForm.dateRange[0]
      params.end_date = filterForm.dateRange[1]
    }
    
    // 添加类型筛选
    if (filterForm.genre) {
      params.genre = filterForm.genre
    }
    
    // axios拦截器会自动添加token，不需要手动设置headers
    const response = await axios.get('/api/v1/behaviors/history/', { params })
    if (response.data.code === 200) {
      histories.value = response.data.data.histories
      total.value = response.data.data.total
    } else {
      ElMessage.error(response.data.message || '获取历史记录失败')
    }
  } catch (error) {
    console.error('获取历史记录错误:', error)
    ElMessage.error('获取历史记录失败，请检查网络')
  } finally {
    loading.value = false
  }
}

// 处理筛选
const handleFilter = () => {
  currentPage.value = 1
  getHistories()
}

// 重置筛选
const resetFilter = () => {
  filterForm.dateRange = null
  filterForm.genre = ''
  filterForm.sortBy = 'date_desc'
  handleFilter()
}

// 删除单个历史记录
const removeHistoryItem = async (historyId) => {
  try {
      // axios拦截器会自动添加token，不需要手动设置headers
      const response = await axios.delete(`/api/v1/behaviors/history/${historyId}/`)
    if (response.data.code === 200) {
      // 从列表中移除该项
      histories.value = histories.value.filter(item => item.id !== historyId)
      total.value--
      ElMessage.success('删除成功')
    } else {
      ElMessage.error(response.data.message || '删除失败')
    }
  } catch (error) {
    console.error('删除历史记录错误:', error)
    ElMessage.error('删除失败，请检查网络')
  }
}

// 清空历史记录
const clearHistory = async () => {
  await ElMessageBox.confirm('确定要清空所有历史记录吗？此操作不可恢复。', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    clearing.value = true
    try {
      // axios拦截器会自动添加token，不需要手动设置headers
      const response = await axios.delete('/api/v1/behaviors/history/clear/')
      if (response.data.code === 200) {
        histories.value = []
        total.value = 0
        ElMessage.success('历史记录已清空')
      } else {
        ElMessage.error(response.data.message || '清空失败')
      }
    } catch (error) {
      console.error('清空历史记录错误:', error)
      ElMessage.error('清空失败，请检查网络')
    } finally {
      clearing.value = false
    }
  }).catch(() => {
    // 取消操作
  })
}

// 处理分页大小变化
const handleSizeChange = (newSize) => {
  pageSize.value = newSize
  getHistories()
}

// 处理当前页码变化
const handleCurrentChange = (newPage) => {
  currentPage.value = newPage
  getHistories()
}

// 格式化观看进度
const progressFormat = (percentage) => {
  return `${percentage}%`
}

// 格式化时长
const formatDuration = (minutes) => {
  if (!minutes) return '0分钟'
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  if (hours > 0) {
    return `${hours}小时${mins}分钟`
  }
  return `${mins}分钟`
}

// 组件挂载时获取数据
onMounted(() => {
  getHistories()
})
</script>

<style scoped>
.history-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.history-header {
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

.history-nav {
  background-color: transparent;
  border-bottom: none;
}

.history-nav .el-menu-item {
  color: #fff;
}

.history-nav .el-menu-item.is-active {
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

.history-main {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  width: 100%;
  flex: 1;
}

.history-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.history-header-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.history-header-section h2 {
  margin: 0;
  font-size: 24px;
  font-weight: bold;
  color: #333;
}

.history-actions {
  display: flex;
  gap: 10px;
}

.filter-section {
  margin-bottom: 20px;
}

.filter-card {
  margin-bottom: 0;
}

.history-list-section {
  flex: 1;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.history-item {
  display: flex;
  background-color: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  overflow: hidden;
  transition: transform 0.3s, box-shadow 0.3s;
}

.history-item:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
}

.movie-poster {
  width: 120px;
  height: 180px;
  object-fit: cover;
  cursor: pointer;
  transition: transform 0.3s;
}

.movie-poster:hover {
  transform: scale(1.05);
}

.movie-info {
  flex: 1;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.movie-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.movie-title {
  margin: 0;
  font-size: 18px;
  font-weight: bold;
  color: #333;
  cursor: pointer;
  transition: color 0.3s;
}

.movie-title:hover {
  color: #409eff;
}

.remove-button {
  color: #f56c6c;
}

.remove-button:hover {
  color: #f78989;
}

.movie-meta {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.movie-genres {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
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

.watch-info {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #909399;
  font-size: 14px;
}

.watch-icon {
  font-size: 16px;
}

.watch-time {
  margin-left: 5px;
}

.watch-progress {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.progress-text {
  font-size: 12px;
  color: #909399;
  text-align: right;
}

.no-histories {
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

.history-footer {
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