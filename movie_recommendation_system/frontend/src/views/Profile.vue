<template>
  <div class="profile-container">
    <!-- 导航栏 -->
    <el-header class="profile-header">
      <div class="header-content">
        <div class="logo">
          <h1>电影推荐平台</h1>
        </div>
        <div class="header-nav">
          <el-menu :default-active="activeIndex" class="profile-nav" mode="horizontal" background-color="#409eff" text-color="#fff" active-text-color="#ffd04b" @select="handleMenuSelect">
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
    <el-main class="profile-main">
      <div class="profile-content">
        <!-- 个人信息卡片 -->
        <el-card class="profile-card" shadow="hover">
          <template #header>
            <h3>个人信息</h3>
          </template>
          <div class="profile-info">
            <div class="avatar-section">
              <el-avatar :size="120" :src="userInfo.avatar || ''" class="profile-avatar">{{ userInfo.username?.charAt(0) || 'U' }}</el-avatar>
              <div class="avatar-actions">
                <el-upload
                  class="avatar-uploader"
                  :auto-upload="false"
                  :show-file-list="false"
                  :on-change="handleAvatarChange"
                  :before-upload="beforeAvatarUpload"
                >
                  <el-button type="primary" size="small">更换头像</el-button>
                </el-upload>
              </div>
            </div>
            <div class="info-section">
              <el-form :model="profileForm" label-width="120px" class="profile-form">
                <el-form-item label="用户名">
                  <el-input v-model="profileForm.username" disabled></el-input>
                </el-form-item>
                <el-form-item label="邮箱">
                  <el-input v-model="profileForm.email" disabled></el-input>
                </el-form-item>
                <el-form-item label="注册时间">
                  <el-input v-model="profileForm.registration_time" disabled></el-input>
                </el-form-item>
                <el-form-item label="上次登录">
                  <el-input v-model="profileForm.last_login" disabled></el-input>
                </el-form-item>
                <el-form-item label="感兴趣的电影类型">
                  <el-select
                    v-model="profileForm.interest_tags"
                    multiple
                    placeholder="请选择您感兴趣的电影类型"
                    collapse-tags
                  >
                    <el-option label="动作" value="动作"></el-option>
                    <el-option label="喜剧" value="喜剧"></el-option>
                    <el-option label="爱情" value="爱情"></el-option>
                    <el-option label="科幻" value="科幻"></el-option>
                    <el-option label="恐怖" value="恐怖"></el-option>
                    <el-option label="剧情" value="剧情"></el-option>
                    <el-option label="悬疑" value="悬疑"></el-option>
                    <el-option label="动画" value="动画"></el-option>
                    <el-option label="纪录片" value="纪录片"></el-option>
                    <el-option label="战争" value="战争"></el-option>
                  </el-select>
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="updateProfile">保存修改</el-button>
                  <el-button @click="resetProfile">重置</el-button>
                </el-form-item>
              </el-form>
            </div>
          </div>
        </el-card>
        
        <!-- 统计信息卡片 -->
        <el-card class="stats-card" shadow="hover">
          <template #header>
            <h3>我的统计</h3>
          </template>
          <div class="stats-grid">
            <div class="stat-item">
              <el-icon class="stat-icon"><Star /></el-icon>
              <div class="stat-content">
                <div class="stat-value">{{ stats.rated_movies }}</div>
                <div class="stat-label">已评分电影</div>
              </div>
            </div>
            <div class="stat-item">
              <el-icon class="stat-icon"><Collection /></el-icon>
              <div class="stat-content">
                <div class="stat-value">{{ stats.favorite_movies }}</div>
                <div class="stat-label">收藏电影</div>
              </div>
            </div>
            <div class="stat-item">
              <el-icon class="stat-icon"><Star /></el-icon>
              <div class="stat-content">
                <div class="stat-value">{{ stats.watched_movies }}</div>
                <div class="stat-label">观看电影</div>
              </div>
            </div>
            <div class="stat-item">
              <el-icon class="stat-icon"><Star /></el-icon>
              <div class="stat-content">
                <div class="stat-value">{{ stats.commented_movies }}</div>
                <div class="stat-label">评论电影</div>
              </div>
            </div>
          </div>
        </el-card>
        
        <!-- 最近活动卡片 -->
        <el-card class="activity-card" shadow="hover">
          <template #header>
            <h3>最近活动</h3>
          </template>
          <div v-if="activities.length > 0" class="activity-list">
            <el-timeline>
              <el-timeline-item
                v-for="activity in activities"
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
      </div>
    </el-main>
    
    <!-- 页脚 -->
    <el-footer class="profile-footer">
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
import { ElMessage, ElNotification } from 'element-plus'
import axios from 'axios'
import { House, Search, Clock, Collection, User, ArrowDown, Star } from '@element-plus/icons-vue'

const router = useRouter()

// 用户信息
const userInfo = ref(JSON.parse((typeof localStorage !== 'undefined' ? localStorage.getItem('userInfo') : null) || '{}'))
const activeIndex = ref('profile')
const loading = ref(false)

// 个人资料表单
const profileForm = reactive({
  username: '',
  email: '',
  registration_time: '',
  last_login: '',
  interest_tags: []
})

// 统计信息
const stats = reactive({
  rated_movies: 0,
  favorite_movies: 0,
  watched_movies: 0,
  commented_movies: 0
})

// 最近活动
const activities = ref([])

// 获取个人信息
const getProfileInfo = async () => {
  loading.value = true
  try {
    // 检查token是否存在
    const token = typeof localStorage !== 'undefined' ? localStorage.getItem('token') : null
    console.log('当前token:', token)
    
    // 如果token不存在，重定向到登录页面
    if (!token) {
      console.log('token不存在，重定向到登录页面')
      router.push('/login')
      return
    }
    
    console.log('axios默认headers:', axios.defaults.headers.common)
    const response = await axios.get('/api/v1/users/me/')
    if (response.data.code === 200) {
        const data = response.data.data
        userInfo.value = data
        profileForm.username = data.username
        profileForm.email = data.email
        profileForm.registration_time = data.registration_time
        profileForm.last_login = data.last_login_time
        profileForm.interest_tags = data.interest_tags || []
        
        // 确保头像URL正确处理
        if (data.avatar && (data.avatar.startsWith('http://') || data.avatar.startsWith('https://'))) {
          console.log('获取到有效的头像URL:', data.avatar)
        } else {
          console.log('获取到的头像URL无效或为空:', data.avatar)
        }
    } else {
      ElMessage.error(response.data.message || '获取个人信息失败')
    }
  } catch (error) {
    console.error('获取个人信息错误:', error)
    console.error('错误详情:', error.response ? error.response.data : error.message)
    
    // 如果是401未授权错误，重定向到登录页面
    if (error.response && error.response.status === 401) {
      console.log('401未授权，重定向到登录页面')
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
      router.push('/login')
      return
    }
    
    ElMessage.error(error.response ? error.response.data.message || '获取个人信息失败' : '获取个人信息失败，请检查网络')
  } finally {
    loading.value = false
  }
}

// 获取统计信息
const getStats = async () => {
  try {
    // 直接在请求中添加Authorization头，确保认证成功
    const token = localStorage.getItem('token')
    const response = await axios.get('/api/v1/profiles/me/stats/', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    if (response.data.code === 200) {
      const data = response.data.data
      stats.rated_movies = data.rated_movies || 0
      stats.favorite_movies = data.favorite_movies || 0
      stats.watched_movies = data.watched_movies || 0
      stats.commented_movies = data.commented_movies || 0
    }
  } catch (error) {
    console.error('获取统计信息失败:', error)
    console.error('错误响应:', error.response)
    
    // 如果是401未授权错误，重定向到登录页面
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
      router.push('/login')
    }
  }
}

// 获取最近活动（模拟数据，因为后端没有提供该API）
const getActivities = async () => {
  // 模拟活动数据
  activities.value = []
}

// 更新个人资料
const updateProfile = async () => {
  try {
    const response = await axios.put('/api/v1/profiles/me/tags/', {
      interest_tags: profileForm.interest_tags
    })
    if (response.data.code === 200) {
      // 更新本地用户信息
      userInfo.value.interest_tags = profileForm.interest_tags
      if (typeof localStorage !== 'undefined') {
        localStorage.setItem('userInfo', JSON.stringify(userInfo.value))
      }
      ElMessage.success('个人资料更新成功')
    } else {
      ElMessage.error(response.data.message || '更新个人资料失败')
    }
  } catch (error) {
    console.error('更新个人资料错误:', error)
    ElMessage.error('更新个人资料失败，请检查网络')
  }
}

// 重置个人资料
const resetProfile = () => {
  getProfileInfo()
}

// 处理头像上传成功
const handleAvatarUpload = (response) => {
  if (response.code === 200) {
    // 处理头像URL
    let avatarUrl = response.data.avatar_url
    let message = '头像更新成功'
    
    // 检查URL类型
    if (!avatarUrl) {
      // 没有URL，使用默认头像
      avatarUrl = ''
    } else if (avatarUrl.startsWith('http://') || avatarUrl.startsWith('https://')) {
      // 完整URL，直接使用
      if (avatarUrl.includes('example.com')) {
        // 模拟URL，使用默认头像
        avatarUrl = ''
        message = '头像上传成功（使用默认头像）'
      }
    } else {
      // 相对路径，在模拟环境中可能不存在对应的图片，使用默认头像
      avatarUrl = ''
      message = '头像上传成功（使用默认头像）'
    }
    
    userInfo.value.avatar = avatarUrl
    if (typeof localStorage !== 'undefined') {
      localStorage.setItem('userInfo', JSON.stringify(userInfo.value))
    }
    
    ElMessage.success(message)
  } else {
    ElMessage.error(response.message || '头像上传失败')
  }
}

// 处理头像上传错误
const handleAvatarUploadError = (error) => {
  console.error('头像上传错误:', error)
  if (error.response) {
    console.error('错误响应:', error.response)
    ElMessage.error(`头像上传失败: ${error.response.status} ${error.response.statusText}`)
  } else if (error.request) {
    console.error('请求发送但无响应:', error.request)
    ElMessage.error('头像上传失败: 服务器无响应')
  } else {
    console.error('请求配置错误:', error.message)
    ElMessage.error(`头像上传失败: ${error.message}`)
  }
}

// 处理头像文件选择（手动上传）
const handleAvatarChange = (file) => {
  // 验证文件
  if (!file || !file.raw) {
    ElMessage.error('请选择有效文件')
    return
  }
  
  // 检查图片格式和大小
  const isImage = file.raw.type.startsWith('image/')
  if (!isImage) {
    ElMessage.error('请上传图片文件')
    return
  }
  const isLt5M = file.raw.size / 1024 / 1024 < 5
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过5MB')
    return
  }
  
  // 创建FormData
  const formData = new FormData()
  formData.append('file', file.raw)
  
  // 手动上传
  axios.post('/api/v1/users/upload-avatar/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
  .then(response => {
    handleAvatarUpload(response.data)
  })
  .catch(error => {
    handleAvatarUploadError(error)
  })
}

// 头像上传前验证
const beforeAvatarUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  if (!isImage) {
    ElMessage.error('请上传图片文件')
    return false
  }
  const isLt5M = file.size / 1024 / 1024 < 5
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过5MB')
    return false
  }
  
  // 检查token是否存在
  const token = typeof localStorage !== 'undefined' ? localStorage.getItem('token') : null
  console.log('头像上传前token:', token)
  console.log('localStorage内容:', typeof localStorage !== 'undefined' ? localStorage : 'localStorage不存在')
  
  return true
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

// 组件挂载时获取数据
onMounted(() => {
  // 确保页面刷新后token仍然有效
  const token = typeof localStorage !== 'undefined' ? localStorage.getItem('token') : null
  if (token) {
    // 无论是否已经设置，都重新设置Authorization头
    axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
    console.log('页面刷新后重新设置token:', token)
  }
  getProfileInfo()
  getStats()
  getActivities()
})
</script>

<style scoped>
.profile-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.profile-header {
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
  max-width: 500px;
  margin: 0 40px;
}

.profile-nav {
  background-color: transparent;
  border-bottom: none;
}

.profile-nav .el-menu-item {
  color: #fff;
}

.profile-nav .el-menu-item.is-active {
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

.profile-main {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  width: 100%;
  flex: 1;
}

.profile-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.profile-card, .stats-card, .activity-card {
  margin-bottom: 20px;
}

.profile-info {
  display: flex;
  gap: 40px;
  align-items: flex-start;
}

.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
  margin-top: 20px;
}

.profile-avatar {
  border: 4px solid #e4e7ed;
}

.avatar-actions {
  display: flex;
  gap: 10px;
}

.info-section {
  flex: 1;
}

.profile-form {
  margin-top: 20px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 8px;
  transition: transform 0.3s, box-shadow 0.3s;
}

.stat-item:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
}

.stat-icon {
  font-size: 40px;
  color: #409eff;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #333;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.activity-list {
  margin-top: 20px;
}

.no-activities {
  text-align: center;
  padding: 40px 0;
}

.profile-footer {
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