<template>
  <div class="movie-detail-container">
    <!-- 导航栏 -->
    <el-header class="movie-detail-header">
      <div class="header-content">
        <div class="logo">
          <h1>电影推荐平台</h1>
        </div>
        <el-menu :default-active="activeIndex" class="movie-detail-nav" mode="horizontal" background-color="#409eff" text-color="#fff" active-text-color="#ffd04b">
          <el-menu-item index="1">
            <template #icon>
              <el-icon><House /></el-icon>
            </template>
            <router-link to="/home" style="color: inherit;">首页</router-link>
          </el-menu-item>
          <el-menu-item index="2">
            <template #icon>
              <el-icon><Search /></el-icon>
            </template>
            <router-link to="/search" style="color: inherit;">搜索</router-link>
          </el-menu-item>
          <el-menu-item index="3">
            <template #icon>
              <el-icon><Star /></el-icon>
            </template>
            <router-link to="/ranking" style="color: inherit;">排行榜</router-link>
          </el-menu-item>
          <el-menu-item index="4">
            <template #icon>
              <el-icon><Clock /></el-icon>
            </template>
            <router-link to="/history" style="color: inherit;">历史记录</router-link>
          </el-menu-item>
          <el-menu-item index="5">
            <template #icon>
              <el-icon><Collection /></el-icon>
            </template>
            <router-link to="/favorites" style="color: inherit;">我的收藏</router-link>
          </el-menu-item>
          <el-menu-item index="6">
            <template #icon>
              <el-icon><User /></el-icon>
            </template>
            <router-link to="/profile" style="color: inherit;">个人中心</router-link>
          </el-menu-item>
        </el-menu>
        <div class="header-user">
          <el-dropdown>
            <span class="user-info">
              <el-avatar :size="32" :src="userInfo.avatar || ''">{{ userInfo.username?.charAt(0) || 'U' }}</el-avatar>
              <span class="username">{{ userInfo.username || '用户' }}</span>
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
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
    <el-main class="movie-detail-main">
      <!-- 电影基本信息 -->
      <section class="movie-basic-info" v-if="!loading">
        <div class="movie-header">
          <img :src="movieInfo.poster_url ? '/api/v1/proxy/image/?url=' + encodeURIComponent(movieInfo.poster_url) : 'https://via.placeholder.com/300x450?text=No+Image'" alt="电影海报" class="movie-poster-large">
          <div class="movie-info-right">
            <h1 class="movie-title-large">{{ movieInfo.title }}</h1>
            <div class="movie-subtitle">{{ movieInfo.original_title }}</div>
            <div class="movie-meta">
              <div class="movie-rating-large">
                <el-rate :model-value="movieInfo.average_rating / 2" disabled show-score text-color="#ff9900" score-template="{value}"></el-rate>
                <span class="rating-count">({{ movieInfo.rating_count }}人评分)</span>
              </div>
              <div class="movie-tags">
                <el-tag v-for="genre in movieInfo.genres" :key="genre" size="medium" type="primary" effect="dark">{{ genre }}</el-tag>
              </div>
              <div class="movie-details">
                <p><strong>导演：</strong>{{ movieInfo.director }}</p>
                <p><strong>主演：</strong>{{ movieInfo.actors.join('、') }}</p>
                <p><strong>上映年份：</strong>{{ movieInfo.release_year }}</p>
                <p><strong>时长：</strong>{{ movieInfo.duration }}分钟</p>
                <p><strong>国家/地区：</strong>{{ movieInfo.country }}</p>
                <p><strong>语言：</strong>{{ movieInfo.language }}</p>
              </div>
            </div>
            <div class="movie-actions">
              <el-button
                type="primary"
                :icon="isCollected ? 'Collection' : 'CirclePlus'"
                :disabled="loadingAction"
                @click="toggleCollect"
                size="large"
              >
                {{ isCollected ? '已收藏' : '收藏' }}
              </el-button>
              <el-button
                type="success"
                :icon="'Star'"
                :disabled="loadingAction"
                @click="showRatingDialog = true"
                size="large"
              >
                评分
              </el-button>
              <el-button
                type="info"
                :icon="'Message'"
                :disabled="loadingAction"
                @click="showCommentDialog = true"
                size="large"
              >
                评论
              </el-button>
              <el-button
                type="warning"
                :icon="'Share'"
                :disabled="loadingAction"
                size="large"
              >
                分享
              </el-button>
            </div>
          </div>
        </div>
        
        <!-- 剧情简介 -->
        <div class="movie-synopsis">
          <h2>剧情简介</h2>
          <p>{{ movieInfo.synopsis }}</p>
        </div>
        
        <!-- 评论区 -->
        <div class="movie-comments">
          <h2>用户评论</h2>
          <el-empty v-if="comments.length === 0" description="暂无评论">
            <el-button type="primary" @click="showCommentDialog = true">发表评论</el-button>
          </el-empty>
          <div v-else class="comments-list">
            <el-card
              v-for="comment in comments"
              :key="comment.id"
              class="comment-card"
              shadow="hover"
            >
              <template #header>
                <div class="comment-header">
                  <div class="comment-user">
                    <el-avatar :size="28">{{ comment.user.username.charAt(0) }}</el-avatar>
                    <span class="comment-username">{{ comment.user.username }}</span>
                  </div>
                  <div class="comment-time">{{ formatDate(comment.timestamp) }}</div>
                </div>
              </template>
              <div class="comment-content">
                {{ comment.comment }}
              </div>
              <div class="comment-rating">
                <el-rate :model-value="comment.rating / 2" disabled text-color="#ff9900"></el-rate>
              </div>
            </el-card>
          </div>
          <div class="comment-pagination" v-if="comments.length > 0">
            <el-pagination
              background
              layout="prev, pager, next"
              :total="totalComments"
              :page-size="10"
              @current-change="handleCommentPageChange"
            ></el-pagination>
          </div>
        </div>
        
        <!-- 相关推荐 -->
        <div class="related-movies">
          <h2>相关推荐</h2>
          <div v-if="relatedMovies.length > 0" class="related-movies-grid">
            <el-card
              v-for="movie in relatedMovies"
              :key="movie.id"
              class="related-movie-card"
              shadow="hover"
              @click="goToMovieDetail(movie.id)"
            >
              <div class="related-movie-content">
                <img
                  :src="movie.poster_url ? '/api/v1/proxy/image/?url=' + encodeURIComponent(movie.poster_url) : 'https://via.placeholder.com/200x300?text=No+Image'"
                  alt="电影海报"
                  class="related-movie-poster"
                >
                <div class="related-movie-title">{{ movie.title }}</div>
                <div class="related-movie-rating">
                  <el-rate :model-value="movie.average_rating / 2" disabled show-score text-color="#ff9900" score-template="{value}"></el-rate>
                </div>
                <div class="related-movie-year">{{ movie.release_year }}</div>
              </div>
            </el-card>
          </div>
          <el-empty v-else description="暂无相关推荐"></el-empty>
        </div>
      </section>
      
      <!-- 加载状态 -->
      <div v-else class="loading-container">
        <el-skeleton :rows="10" animated></el-skeleton>
      </div>
    </el-main>
    
    <!-- 评分对话框 -->
    <el-dialog
      v-model="showRatingDialog"
      title="为电影评分"
      width="400px"
      center
    >
      <el-form :model="ratingForm" :rules="ratingRules" ref="ratingFormRef" label-position="top">
        <el-form-item prop="rating">
          <label>评分</label>
          <el-rate v-model="ratingForm.rating" :max="5" show-score text-color="#ff9900"></el-rate>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showRatingDialog = false">取消</el-button>
          <el-button type="primary" :loading="submittingRating" @click="handleRatingSubmit">
            确定
          </el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 评论对话框 -->
    <el-dialog
      v-model="showCommentDialog"
      title="发表评论"
      width="500px"
      center
    >
      <el-form :model="commentForm" :rules="commentRules" ref="commentFormRef" label-position="top">
        <el-form-item prop="rating">
          <label>评分</label>
          <el-rate v-model="commentForm.rating" :max="5" show-score text-color="#ff9900"></el-rate>
        </el-form-item>
        <el-form-item prop="comment">
          <label>评论内容</label>
          <el-input
            v-model="commentForm.comment"
            type="textarea"
            rows="4"
            placeholder="请输入您的评论"
          ></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showCommentDialog = false">取消</el-button>
          <el-button type="primary" :loading="submittingComment" @click="handleCommentSubmit">
            发布
          </el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 页脚 -->
    <el-footer class="movie-detail-footer">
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
import { ref, reactive, onMounted, computed, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { House, Search, Star, Clock, Collection, User, ArrowDown, CirclePlus } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const movieId = route.params.id

const activeIndex = ref('2')
const userInfo = ref(JSON.parse(typeof localStorage !== 'undefined' ? localStorage.getItem('userInfo') || '{}' : '{}'))
const movieInfo = ref({})
const comments = ref([])
const relatedMovies = ref([])
const loading = ref(true)
const loadingAction = ref(false)
const isCollected = ref(false)
const showRatingDialog = ref(false)
const showCommentDialog = ref(false)
const submittingRating = ref(false)
const submittingComment = ref(false)
const totalComments = ref(0)
const ratingFormRef = ref()
const commentFormRef = ref()

// 评分表单
const ratingForm = reactive({
  rating: 3
})

// 评论表单
const commentForm = reactive({
  rating: 3,
  comment: ''
})

// 表单验证规则
const ratingRules = {
  rating: [
    { required: true, message: '请选择评分', trigger: 'change' }
  ]
}

const commentRules = {
  rating: [
    { required: true, message: '请选择评分', trigger: 'change' }
  ],
  comment: [
    { required: true, message: '请输入评论内容', trigger: 'blur' },
    { min: 10, message: '评论内容至少10个字符', trigger: 'blur' }
  ]
}

// 跳转到个人中心
const goToProfile = () => {
  router.push('/profile')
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

// 获取电影详情
const getMovieDetail = async () => {
  loading.value = true
  try {
    const response = await axios.get(`/api/v1/movies/${movieId}/`)
    if (response.data.code === 200) {
      movieInfo.value = response.data.data
      // 记录浏览行为
      recordViewBehavior()
      // 检查是否已收藏
      checkCollectionStatus()
    } else {
      ElMessage.error(response.data.message || '获取电影详情失败')
      router.push('/home')
    }
  } catch (error) {
    console.error('获取电影详情错误:', error)
    ElMessage.error('获取电影详情失败，请检查网络')
    router.push('/home')
  } finally {
    loading.value = false
  }
}

// 获取评论
const getComments = async () => {
  try {
    const response = await axios.get(`/api/v1/behaviors/?type=comment&movie_id=${movieId}&page=1&limit=10`)
    if (response.data.code === 200) {
      comments.value = response.data.data.behaviors
      totalComments.value = response.data.data.total
    }
  } catch (error) {
    console.error('获取评论错误:', error)
  }
}

// 获取相关推荐
const getRelatedMovies = async () => {
  try {
    const response = await axios.get(`/api/v1/movies/${movieId}/related/?limit=6`)
    if (response.data.code === 200) {
      relatedMovies.value = response.data.data.movies
    }
  } catch (error) {
    console.error('获取相关推荐错误:', error)
  }
}

// 记录浏览行为
const recordViewBehavior = async () => {
  try {
    await axios.post('/api/v1/behaviors/view/', {
      movie: movieId,
      duration: 0 // 初始时长为0，实际应用中可以根据实际观看时长更新
    })
  } catch (error) {
    console.error('记录浏览行为错误:', error)
  }
}

// 检查收藏状态
const checkCollectionStatus = async () => {
  try {
    const response = await axios.get(`/api/v1/behaviors/?type=collect&movie_id=${movieId}`)
    if (response.data.code === 200) {
      isCollected.value = response.data.data.total > 0
    }
  } catch (error) {
    console.error('检查收藏状态错误:', error)
  }
}

// 切换收藏状态
const toggleCollect = async () => {
  loadingAction.value = true
  try {
    if (isCollected.value) {
      // 取消收藏
      await axios.delete(`/api/v1/behaviors/collect/${movieId}/`)
      isCollected.value = false
      ElMessage.success('取消收藏成功')
    } else {
      // 收藏
      await axios.post('/api/v1/behaviors/collect/', {
        movie: movieId
      })
      isCollected.value = true
      ElMessage.success('收藏成功')
    }
  } catch (error) {
    console.error('切换收藏状态错误:', error)
    ElMessage.error('操作失败，请检查网络')
  } finally {
    loadingAction.value = false
  }
}

// 提交评分
const handleRatingSubmit = async () => {
  if (!ratingFormRef.value) return
  
  await ratingFormRef.value.validate(async (valid) => {
    if (valid) {
      submittingRating.value = true
      try {
        await axios.post('/api/v1/behaviors/rate/', {
          movie: movieId,
          rating: ratingForm.rating * 2
        })
        ElMessage.success('评分成功')
        showRatingDialog.value = false
        // 更新本地评分
        getMovieDetail()
      } catch (error) {
        console.error('提交评分错误:', error)
        ElMessage.error('评分失败，请检查网络')
      } finally {
        submittingRating.value = false
      }
    }
  })
}

// 提交评论
const handleCommentSubmit = async () => {
  if (!commentFormRef.value) return
  
  await commentFormRef.value.validate(async (valid) => {
    if (valid) {
      submittingComment.value = true
      try {
        await axios.post('/api/v1/behaviors/comment/', {
          movie: movieId,
          rating: commentForm.rating * 2,
          comment: commentForm.comment
        })
        ElMessage.success('评论发表成功')
        showCommentDialog.value = false
        // 重置表单
        commentForm.rating = 5
        commentForm.comment = ''
        // 更新评论列表
        getComments()
        // 更新本地评分
        getMovieDetail()
      } catch (error) {
        console.error('提交评论错误:', error)
        ElMessage.error('评论发表失败，请检查网络')
      } finally {
        submittingComment.value = false
      }
    }
  })
}

// 跳转到电影详情
const goToMovieDetail = (movieId) => {
  router.push(`/movie/${movieId}`)
}

// 格式化日期
const formatDate = (dateString) => {
  try {
    // 确保dateString是字符串类型
    if (typeof dateString === 'string') {
      // 处理后端返回的日期格式：YYYY-MM-DD HH:MM:SS
      const date = new Date(dateString.replace(' ', 'T') + 'Z')
      return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
    }
    return 'Invalid Date'
  } catch (error) {
    console.error('日期格式化错误:', error)
    return 'Invalid Date'
  }
}

// 处理评论分页
const handleCommentPageChange = async (page) => {
  // 这里可以实现评论分页加载
  getComments()
}

// 组件挂载时获取数据
onMounted(() => {
  getMovieDetail()
  getComments()
  getRelatedMovies()
})
</script>

<style scoped>
.movie-detail-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.movie-detail-header {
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

.movie-detail-nav {
  flex: 1;
  justify-content: center;
  background-color: transparent;
  border-bottom: none;
}

.movie-detail-nav .el-menu-item {
  color: #fff;
}

.movie-detail-nav .el-menu-item.is-active {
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

.movie-detail-main {
  flex: 1;
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  width: 100%;
}

.movie-basic-info {
  margin-bottom: 30px;
}

.movie-header {
  display: flex;
  gap: 30px;
  margin-bottom: 30px;
  background-color: #fff;
  padding: 20px;
  border-radius: 10px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.movie-poster-large {
  width: 300px;
  height: 450px;
  object-fit: cover;
  border-radius: 8px;
}

.movie-info-right {
  flex: 1;
}

.movie-title-large {
  margin: 0 0 10px;
  font-size: 32px;
  font-weight: bold;
  color: #333;
}

.movie-subtitle {
  margin: 0 0 20px;
  font-size: 18px;
  color: #666;
}

.movie-meta {
  margin-bottom: 30px;
}

.movie-rating-large {
  margin-bottom: 20px;
}

.rating-count {
  margin-left: 10px;
  font-size: 14px;
  color: #666;
}

.movie-tags {
  margin-bottom: 20px;
}

.movie-tags .el-tag {
  margin-right: 8px;
  margin-bottom: 8px;
}

.movie-details p {
  margin: 8px 0;
  font-size: 16px;
  color: #333;
}

.movie-actions {
  display: flex;
  gap: 15px;
}

.movie-synopsis {
  background-color: #fff;
  padding: 20px;
  border-radius: 10px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  margin-bottom: 30px;
}

.movie-synopsis h2 {
  margin: 0 0 15px;
  font-size: 24px;
  font-weight: bold;
  color: #333;
  border-bottom: 2px solid #409eff;
  padding-bottom: 10px;
}

.movie-synopsis p {
  font-size: 16px;
  line-height: 1.8;
  color: #333;
  text-indent: 2em;
}

.movie-comments {
  background-color: #fff;
  padding: 20px;
  border-radius: 10px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  margin-bottom: 30px;
}

.movie-comments h2 {
  margin: 0 0 20px;
  font-size: 24px;
  font-weight: bold;
  color: #333;
  border-bottom: 2px solid #409eff;
  padding-bottom: 10px;
}

.comments-list {
  margin-bottom: 20px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.comment-card {
  transition: transform 0.3s, box-shadow 0.3s;
}

.comment-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.comment-user {
  display: flex;
  align-items: center;
}

.comment-username {
  margin-left: 10px;
  font-weight: bold;
  color: #333;
}

.comment-time {
  font-size: 12px;
  color: #999;
}

.comment-content {
  margin: 10px 0;
  font-size: 14px;
  line-height: 1.6;
  color: #333;
}

.comment-rating {
  margin-top: 10px;
  display: flex;
  align-items: center;
}

.comment-pagination {
  text-align: center;
}

.related-movies {
  background-color: #fff;
  padding: 20px;
  border-radius: 10px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.related-movies h2 {
  margin: 0 0 20px;
  font-size: 24px;
  font-weight: bold;
  color: #333;
  border-bottom: 2px solid #409eff;
  padding-bottom: 10px;
}

.related-movies-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 20px;
}

.related-movie-card {
  cursor: pointer;
  transition: transform 0.3s, box-shadow 0.3s;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.related-movie-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
}

.related-movie-poster {
  width: 100%;
  height: 240px;
  object-fit: cover;
  border-radius: 8px 8px 0 0;
}

.related-movie-title {
  font-size: 14px;
  font-weight: bold;
  margin: 10px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.related-movie-rating {
  margin-top: auto;
  padding: 10px 0;
}

.related-movie-year {
  font-size: 12px;
  color: #999;
  margin-top: 5px;
}

.movie-detail-footer {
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

.loading-container {
  background-color: #fff;
  padding: 20px;
  border-radius: 10px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.dialog-footer {
  display: flex;
  justify-content: center;
  gap: 20px;
}
</style>