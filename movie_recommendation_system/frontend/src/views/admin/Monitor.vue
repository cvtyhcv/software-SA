<template>
  <div class="admin-monitor-container">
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
          <el-menu-item index="dashboard" @click="$router.push('/admin/dashboard')">
            <template #icon>
              <el-icon><DataAnalysis /></el-icon>
            </template>
            仪表盘
          </el-menu-item>
          <el-menu-item index="users" @click="$router.push('/admin/users')">
            <template #icon>
              <el-icon><User /></el-icon>
            </template>
            用户管理
          </el-menu-item>
          <el-menu-item index="movies" @click="$router.push('/admin/movies')">
            <template #icon>
              <el-icon><VideoPlay /></el-icon>
            </template>
            电影管理
          </el-menu-item>
          <el-menu-item index="monitor">
            <template #icon>
              <el-icon><Monitor /></el-icon>
            </template>
            <span>系统监控</span>
          </el-menu-item>
          <el-menu-item index="logout" @click="handleLogout">
            <template #icon>
              <el-icon><SwitchButton /></el-icon>
            </template>
            退出登录
          </el-menu-item>
        </el-menu>
      </el-aside>
      <el-main class="admin-main">
        <div class="main-header">
          <h1>系统监控</h1>
          <div class="header-actions">
            <el-button type="primary" size="small" @click="refreshMetrics">
              <template #icon>
                <el-icon><Refresh /></el-icon>
              </template>
              刷新数据
            </el-button>
          </div>
        </div>
        
        <!-- 系统状态概览 -->
        <div class="status-grid">
          <el-card shadow="hover" class="status-card">
            <div class="status-content">
              <div class="status-header">
                <h3>系统状态</h3>
                <el-tag :type="systemStatus === 'normal' ? 'success' : 'danger'" size="small">
                  {{ systemStatus === 'normal' ? '正常' : '异常' }}
                </el-tag>
              </div>
              <div class="status-details">
                <div class="status-item">
                  <span class="status-label">服务器IP:</span>
                  <span class="status-value">{{ serverIp }}</span>
                </div>
                <div class="status-item">
                  <span class="status-label">当前时间:</span>
                  <span class="status-value">{{ currentTime }}</span>
                </div>
                <div class="status-item">
                  <span class="status-label">系统运行时间:</span>
                  <span class="status-value">{{ uptime }}</span>
                </div>
              </div>
            </div>
          </el-card>
          
          <el-card shadow="hover" class="status-card">
            <div class="status-content">
              <div class="status-header">
                <h3>API 请求统计</h3>
              </div>
              <div class="api-stats">
                <div class="stat-item">
                  <div class="stat-title">今日请求数</div>
                  <div class="stat-value">{{ apiStats.today_requests }}</div>
                </div>
                <div class="stat-item">
                  <div class="stat-title">昨日请求数</div>
                  <div class="stat-value">{{ apiStats.yesterday_requests }}</div>
                </div>
                <div class="stat-item">
                  <div class="stat-title">平均响应时间</div>
                  <div class="stat-value">{{ apiStats.avg_response_time }}ms</div>
                </div>
                <div class="stat-item">
                  <div class="stat-title">成功率</div>
                  <div class="stat-value">{{ apiStats.success_rate }}%</div>
                </div>
              </div>
            </div>
          </el-card>
          
          <el-card shadow="hover" class="status-card">
            <div class="status-content">
              <div class="status-header">
                <h3>数据库状态</h3>
              </div>
              <div class="db-stats">
                <div class="stat-item">
                  <div class="stat-title">MySQL 连接数</div>
                  <div class="stat-value">{{ dbStats.mysql_connections }}</div>
                </div>
                <div class="stat-item">
                  <div class="stat-title">Redis 连接数</div>
                  <div class="stat-value">{{ dbStats.redis_connections }}</div>
                </div>
                <div class="stat-item">
                  <div class="stat-title">MySQL 状态</div>
                  <el-tag :type="dbStats.mysql_status === 'connected' ? 'success' : 'danger'" size="small">
                    {{ dbStats.mysql_status === 'connected' ? '已连接' : '未连接' }}
                  </el-tag>
                </div>
                <div class="stat-item">
                  <div class="stat-title">Redis 状态</div>
                  <el-tag :type="dbStats.redis_status === 'connected' ? 'success' : 'danger'" size="small">
                    {{ dbStats.redis_status === 'connected' ? '已连接' : '未连接' }}
                  </el-tag>
                </div>
              </div>
            </div>
          </el-card>
          
          <el-card shadow="hover" class="status-card">
            <div class="status-content">
              <div class="status-header">
                <h3>资源使用率</h3>
              </div>
              <div class="resource-stats">
                <div class="resource-item">
                  <div class="resource-label">CPU 使用率</div>
                  <el-progress :percentage="resourceUsage.cpu" :format="(percentage) => `${percentage}%`" size="small"></el-progress>
                </div>
                <div class="resource-item">
                  <div class="resource-label">内存使用率</div>
                  <el-progress :percentage="resourceUsage.memory" :format="(percentage) => `${percentage}%`" size="small"></el-progress>
                </div>
                <div class="resource-item">
                  <div class="resource-label">磁盘使用率</div>
                  <el-progress :percentage="resourceUsage.disk" :format="(percentage) => `${percentage}%`" size="small"></el-progress>
                </div>
              </div>
            </div>
          </el-card>
        </div>
        
        <!-- 系统日志 -->
        <el-card shadow="hover" class="logs-card">
          <template #header>
            <div class="logs-header">
              <h3>系统日志</h3>
              <el-select v-model="logLevel" placeholder="选择日志级别" size="small" clearable @change="getSystemLogs">
                <el-option label="全部" value=""></el-option>
                <el-option label="INFO" value="info"></el-option>
                <el-option label="WARNING" value="warning"></el-option>
                <el-option label="ERROR" value="error"></el-option>
                <el-option label="DEBUG" value="debug"></el-option>
              </el-select>
            </div>
          </template>
          <div class="logs-container">
            <el-table
              :data="systemLogs"
              style="width: 100%"
              border
              stripe
              :loading="loadingLogs"
              height="400"
              v-loading="loadingLogs"
            >
              <el-table-column prop="timestamp" label="时间" width="200"></el-table-column>
              <el-table-column prop="level" label="级别" width="100">
                <template #default="scope">
                  <el-tag
                    :type="getLogLevelColor(scope.row.level)"
                    size="small"
                  >
                    {{ scope.row.level.toUpperCase() }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="message" label="日志信息" min-width="600"></el-table-column>
              <el-table-column prop="source" label="来源" width="150"></el-table-column>
            </el-table>
          </div>
        </el-card>
        
        <!-- 最近请求 -->
        <el-card shadow="hover" class="requests-card">
          <template #header>
            <h3>最近API请求</h3>
          </template>
          <div class="requests-container">
            <el-table
              :data="recentRequests"
              style="width: 100%"
              border
              stripe
              :loading="loadingRequests"
              height="300"
            >
              <el-table-column prop="timestamp" label="时间" width="180"></el-table-column>
              <el-table-column prop="path" label="请求路径" width="300"></el-table-column>
              <el-table-column prop="method" label="方法" width="80">
                <template #default="scope">
                  <el-tag
                    :type="getMethodColor(scope.row.method)"
                    size="small"
                  >
                    {{ scope.row.method }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="status" label="状态码" width="80">
                <template #default="scope">
                  <el-tag
                    :type="getStatusCodeColor(scope.row.status)"
                    size="small"
                  >
                    {{ scope.row.status }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="response_time" label="响应时间" width="100">
                <template #default="scope">
                  <span>{{ scope.row.response_time }}ms</span>
                </template>
              </el-table-column>
              <el-table-column prop="client_ip" label="客户端IP" width="150"></el-table-column>
            </el-table>
          </div>
        </el-card>
      </el-main>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { User, VideoPlay, DataAnalysis, Monitor, SwitchButton, ArrowDown, Refresh } from '@element-plus/icons-vue'

const router = useRouter()

// 管理员信息
const adminInfo = ref(JSON.parse(localStorage.getItem('adminInfo') || '{}'))
const activeMenu = ref('monitor')
const loadingMetrics = ref(false)
const loadingLogs = ref(false)
const loadingRequests = ref(false)
const logLevel = ref('')

// 系统状态数据
const systemStatus = ref('normal')
const serverIp = ref('127.0.0.1')
const currentTime = ref('')
const uptime = ref('0d 0h 0m 0s')

// API 统计数据
const apiStats = reactive({
  today_requests: 0,
  yesterday_requests: 0,
  avg_response_time: 0,
  success_rate: 100
})

// 数据库状态
const dbStats = reactive({
  mysql_connections: 0,
  redis_connections: 0,
  mysql_status: 'connected',
  redis_status: 'connected'
})

// 资源使用率
const resourceUsage = reactive({
  cpu: 0,
  memory: 0,
  disk: 0
})

// 系统日志
const systemLogs = ref([])

// 最近请求
const recentRequests = ref([])

// 获取日志级别颜色
const getLogLevelColor = (level) => {
  switch (level.toLowerCase()) {
    case 'error':
      return 'danger'
    case 'warning':
      return 'warning'
    case 'info':
      return 'info'
    case 'debug':
      return 'primary'
    default:
      return 'default'
  }
}

// 获取请求方法颜色
const getMethodColor = (method) => {
  switch (method.toUpperCase()) {
    case 'GET':
      return 'primary'
    case 'POST':
      return 'success'
    case 'PUT':
      return 'warning'
    case 'DELETE':
      return 'danger'
    case 'PATCH':
      return 'info'
    default:
      return 'default'
  }
}

// 获取状态码颜色
const getStatusCodeColor = (status) => {
  if (status >= 200 && status < 300) {
    return 'success'
  } else if (status >= 300 && status < 400) {
    return 'warning'
  } else if (status >= 400) {
    return 'danger'
  }
  return 'default'
}

// 获取系统指标
const getSystemMetrics = async () => {
  loadingMetrics.value = true
  try {
    const response = await axios.get('/api/v1/admins/monitor/metrics')
    if (response.data.code === 200) {
      const data = response.data.data
      systemStatus.value = data.system_status
      serverIp.value = data.server_ip
      currentTime.value = data.current_time
      uptime.value = data.uptime
      Object.assign(apiStats, data.api_stats)
      Object.assign(dbStats, data.db_stats)
      Object.assign(resourceUsage, data.resource_usage)
    } else {
      ElMessage.error(response.data.message || '获取系统指标失败')
    }
  } catch (error) {
    console.error('获取系统指标错误:', error)
    ElMessage.error('获取系统指标失败，请检查网络')
  } finally {
    loadingMetrics.value = false
  }
}

// 获取系统日志
const getSystemLogs = async () => {
  loadingLogs.value = true
  try {
    const params = {}
    if (logLevel.value) {
      params.level = logLevel.value
    }
    const response = await axios.get('/api/v1/admins/monitor/logs', { params })
    if (response.data.code === 200) {
      systemLogs.value = response.data.data.logs
    } else {
      ElMessage.error(response.data.message || '获取系统日志失败')
    }
  } catch (error) {
    console.error('获取系统日志错误:', error)
    ElMessage.error('获取系统日志失败，请检查网络')
  } finally {
    loadingLogs.value = false
  }
}

// 获取最近请求
const getRecentRequests = async () => {
  loadingRequests.value = true
  try {
    const response = await axios.get('/api/v1/admins/monitor/requests')
    if (response.data.code === 200) {
      recentRequests.value = response.data.data.requests
    } else {
      ElMessage.error(response.data.message || '获取最近请求失败')
    }
  } catch (error) {
    console.error('获取最近请求错误:', error)
    ElMessage.error('获取最近请求失败，请检查网络')
  } finally {
    loadingRequests.value = false
  }
}

// 刷新数据
const refreshMetrics = () => {
  getSystemMetrics()
  getSystemLogs()
  getRecentRequests()
}

// 退出登录
const handleLogout = () => {
  localStorage.removeItem('adminToken')
  localStorage.removeItem('adminInfo')
  axios.defaults.headers.common['Authorization'] = ''
  ElMessage.success('退出登录成功')
  router.push('/admin/login')
}

// 更新当前时间
const updateCurrentTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN')
}

// 组件挂载时获取数据
onMounted(() => {
  // 初始化获取数据
  getSystemMetrics()
  getSystemLogs()
  getRecentRequests()
  
  // 每秒更新当前时间
  updateCurrentTime()
  setInterval(updateCurrentTime, 1000)
  
  // 每分钟刷新一次系统指标
  setInterval(() => {
    getSystemMetrics()
    getRecentRequests()
  }, 60000)
})
</script>

<style scoped>
.admin-monitor-container {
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

/* 状态卡片样式 */
.status-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}

.status-card {
  height: 200px;
  transition: transform 0.3s, box-shadow 0.3s;
}

.status-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
}

.status-content {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.status-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.status-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: normal;
  color: #666;
}

.status-details {
  display: flex;
  flex-direction: column;
  gap: 15px;
  flex: 1;
}

.status-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.status-label {
  color: #909399;
  font-size: 14px;
}

.status-value {
  font-weight: bold;
  font-size: 14px;
}

/* API 统计样式 */
.api-stats {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  flex: 1;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 10px;
  align-items: center;
  justify-content: center;
}

.stat-title {
  font-size: 14px;
  color: #909399;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #333;
}

/* 数据库状态样式 */
.db-stats {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  flex: 1;
}

/* 资源使用率样式 */
.resource-stats {
  display: flex;
  flex-direction: column;
  gap: 20px;
  flex: 1;
  justify-content: center;
}

.resource-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.resource-label {
  font-size: 14px;
  color: #909399;
}

/* 日志和请求样式 */
.logs-card, .requests-card {
  margin-bottom: 20px;
}

.logs-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logs-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.logs-container, .requests-container {
  margin-top: 20px;
}
</style>