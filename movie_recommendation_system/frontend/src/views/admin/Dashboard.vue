<template>
  <div class="admin-dashboard-container">
    <!-- 管理员导航 -->
    <div class="admin-layout">
      <el-aside width="200px" class="admin-sidebar">
        <div class="sidebar-header">
          <h2>管理员后台</h2>
        </div>
        <el-menu
          :default-active="activeMenu"
          class="admin-menu"
          background-color="#304156"
          text-color="#bfcbd9"
          active-text-color="#409eff"
        >
          <el-menu-item index="dashboard">
            <template #icon>
              <el-icon><DataAnalysis /></el-icon>
            </template>
            <span>仪表盘</span>
          </el-menu-item>
          <el-menu-item index="users" @click="$router.push('/admin/users')">
            <template #icon>
              <el-icon><User /></el-icon>
            </template>
            <span>用户管理</span>
          </el-menu-item>
          <el-menu-item index="movies" @click="$router.push('/admin/movies')">
            <template #icon>
              <el-icon><VideoPlay /></el-icon>
            </template>
            <span>电影管理</span>
          </el-menu-item>
          <el-menu-item index="monitor" @click="$router.push('/admin/monitor')">
            <template #icon>
              <el-icon><Monitor /></el-icon>
            </template>
            <span>系统监控</span>
          </el-menu-item>
          <el-menu-item index="logout" @click="handleLogout">
            <template #icon>
              <el-icon><SwitchButton /></el-icon>
            </template>
            <span>退出登录</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      <el-main class="admin-main">
        <div class="main-header">
          <h1>仪表盘</h1>
          <div class="header-actions">
            <el-dropdown>
              <span class="user-info">
                <el-avatar :size="32" :src="adminInfo.avatar || ''">{{ adminInfo.username?.charAt(0) || 'A' }}</el-avatar>
                <span class="username">{{ adminInfo.username || '管理员' }}</span>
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
        
        <!-- 统计卡片 -->
        <div class="stats-grid">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-header">
                <h3>总用户数</h3>
                <el-icon class="stat-icon"><User /></el-icon>
              </div>
              <div class="stat-value">{{ dashboardStats.total_users }}</div>
              <div class="stat-change">
                <el-icon class="change-icon"><ArrowUp /></el-icon>
                <span class="change-value">+{{ dashboardStats.user_growth }}%</span>
                <span class="change-label">较上月</span>
              </div>
            </div>
          </el-card>
          
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-header">
                <h3>总电影数</h3>
                <el-icon class="stat-icon"><VideoPlay /></el-icon>
              </div>
              <div class="stat-value">{{ dashboardStats.total_movies }}</div>
              <div class="stat-change">
                <el-icon class="change-icon"><ArrowUp /></el-icon>
                <span class="change-value">+{{ dashboardStats.movie_growth }}%</span>
                <span class="change-label">较上月</span>
              </div>
            </div>
          </el-card>
          
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-header">
                <h3>今日活跃用户</h3>
                <el-icon class="stat-icon"><Rank /></el-icon>
              </div>
              <div class="stat-value">{{ dashboardStats.daily_active_users }}</div>
              <div class="stat-change">
                <el-icon :class="dashboardStats.daily_active_change >= 0 ? 'change-icon up' : 'change-icon down'">
                  <ArrowUp v-if="dashboardStats.daily_active_change >= 0" />
                  <ArrowDown v-else />
                </el-icon>
                <span :class="dashboardStats.daily_active_change >= 0 ? 'change-value up' : 'change-value down'">
                  {{ dashboardStats.daily_active_change >= 0 ? '+' : '' }}{{ dashboardStats.daily_active_change }}%
                </span>
                <span class="change-label">较昨日</span>
              </div>
            </div>
          </el-card>
          
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-header">
                <h3>总评分数</h3>
                <el-icon class="stat-icon"><Star /></el-icon>
              </div>
              <div class="stat-value">{{ dashboardStats.total_ratings }}</div>
              <div class="stat-change">
                <el-icon class="change-icon"><ArrowUp /></el-icon>
                <span class="change-value">+{{ dashboardStats.rating_growth }}%</span>
                <span class="change-label">较上月</span>
              </div>
            </div>
          </el-card>
        </div>
        
        <!-- 图表区域 -->
        <div class="charts-grid">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="chart-header">
                <h3>用户增长趋势</h3>
                <el-select v-model="timeRange" placeholder="选择时间范围" size="small">
                  <el-option label="最近7天" value="7d"></el-option>
                  <el-option label="最近30天" value="30d"></el-option>
                  <el-option label="最近90天" value="90d"></el-option>
                  <el-option label="最近1年" value="1y"></el-option>
                </el-select>
              </div>
            </template>
            <div class="chart-container">
              <!-- 这里可以放置图表组件，例如ECharts -->
              <div class="placeholder-chart">用户增长趋势图表</div>
            </div>
          </el-card>
          
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="chart-header">
                <h3>电影分类分布</h3>
              </div>
            </template>
            <div class="chart-container">
              <!-- 这里可以放置图表组件，例如ECharts -->
              <div class="placeholder-chart">电影分类分布图表</div>
            </div>
          </el-card>
        </div>
        
        <!-- 最近活动 -->
        <el-card shadow="hover" class="activity-card">
          <template #header>
            <h3>最近活动</h3>
          </template>
          <div v-if="recentActivities.length > 0" class="activity-list">
            <el-timeline>
              <el-timeline-item
                v-for="activity in recentActivities"
                :key="activity.id"
                :timestamp="activity.timestamp"
                :type="activity.type"
              >
                {{ activity.content }}
              </el-timeline-item>
            </el-timeline>
          </div>
          <div v-else class="no-activities">
            <el-empty description="暂无活动记录"></el-empty>
          </div>
        </el-card>
      </el-main>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { User, VideoPlay, DataAnalysis, Monitor, SwitchButton, ArrowDown, ArrowUp, ArrowDown as ArrowDownIcon, Rank, Star } from '@element-plus/icons-vue'

const router = useRouter()

// 管理员信息
const adminInfo = ref(JSON.parse(localStorage.getItem('adminInfo') || '{}'))
const activeMenu = ref('dashboard')
const loading = ref(false)
const timeRange = ref('30d')

// 仪表盘统计
const dashboardStats = reactive({
  total_users: 0,
  user_growth: 0,
  total_movies: 0,
  movie_growth: 0,
  daily_active_users: 0,
  daily_active_change: 0,
  total_ratings: 0,
  rating_growth: 0
})

// 最近活动
const recentActivities = ref([])

// 退出登录
const handleLogout = () => {
  localStorage.removeItem('adminToken')
  localStorage.removeItem('adminInfo')
  axios.defaults.headers.common['Authorization'] = ''
  ElMessage.success('退出登录成功')
  router.push('/admin/login')
}

// 获取仪表盘数据
const getDashboardData = async () => {
  loading.value = true
  try {
    const response = await axios.get('/api/v1/admins/dashboard')
    if (response.data.code === 200) {
      Object.assign(dashboardStats, response.data.data.stats)
      recentActivities.value = response.data.data.recent_activities
    } else {
      ElMessage.error(response.data.message || '获取仪表盘数据失败')
    }
  } catch (error) {
    console.error('获取仪表盘数据错误:', error)
    ElMessage.error('获取仪表盘数据失败，请检查网络')
  } finally {
    loading.value = false
  }
}

// 组件挂载时获取数据
onMounted(() => {
  getDashboardData()
})
</script>

<style scoped>
.admin-dashboard-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background-color: #f5f7fa;
}

.admin-layout {
  display: flex;
  flex: 1;
  height: calc(100vh - 60px);
}

.admin-sidebar {
  background-color: #304156;
  color: #bfcbd9;
  height: 100%;
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
  overflow-y: auto;
}

.sidebar-header {
  padding: 20px;
  background-color: #263445;
  text-align: center;
}

.sidebar-header h2 {
  margin: 0;
  font-size: 18px;
  color: #fff;
}

.admin-menu {
  background-color: #304156;
  border-right: none;
}

.admin-main {
  margin-left: 200px;
  padding: 20px;
  background-color: #f5f7fa;
  overflow-y: auto;
}

.main-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.main-header h1 {
  margin: 0;
  font-size: 24px;
  font-weight: bold;
  color: #333;
}

.header-actions {
  display: flex;
  gap: 10px;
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
  background-color: rgba(64, 158, 255, 0.1);
}

.username {
  margin-left: 8px;
  margin-right: 4px;
  font-size: 14px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}

.stat-card {
  height: 180px;
  transition: transform 0.3s, box-shadow 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
}

.stat-content {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.stat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.stat-header h3 {
  margin: 0;
  font-size: 16px;
  color: #909399;
  font-weight: normal;
}

.stat-icon {
  font-size: 24px;
  color: #409eff;
}

.stat-value {
  font-size: 48px;
  font-weight: bold;
  color: #333;
  margin-bottom: 15px;
}

.stat-change {
  display: flex;
  align-items: center;
  gap: 5px;
  margin-top: auto;
}

.change-icon {
  font-size: 14px;
  color: #67c23a;
}

.change-icon.down {
  color: #f56c6c;
}

.change-value {
  font-size: 14px;
  font-weight: bold;
  color: #67c23a;
}

.change-value.down {
  color: #f56c6c;
}

.change-label {
  font-size: 12px;
  color: #909399;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}

.chart-card {
  height: 400px;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chart-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.chart-container {
  height: calc(100% - 60px);
  display: flex;
  align-items: center;
  justify-content: center;
}

.placeholder-chart {
  font-size: 18px;
  color: #909399;
  text-align: center;
}

.activity-card {
  margin-bottom: 0;
}

.activity-list {
  margin-top: 20px;
}

.no-activities {
  text-align: center;
  padding: 40px 0;
}
</style>
