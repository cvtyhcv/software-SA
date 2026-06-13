<template>
  <div class="admin-movies-container">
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
          <el-menu-item index="movies">
            <template #icon>
              <el-icon><VideoPlay /></el-icon>
            </template>
            <span>电影管理</span>
          </el-menu-item>
          <el-menu-item index="monitor" @click="$router.push('/admin/monitor')">
            <template #icon>
              <el-icon><Monitor /></el-icon>
            </template>
            系统监控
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
          <h1>电影管理</h1>
          <div class="header-actions">
            <el-input
              v-model="searchQuery"
              placeholder="搜索电影名称、导演或演员"
              prefix-icon="Search"
              clearable
              size="small"
              style="width: 300px; margin-right: 10px;"
              @keyup.enter="handleSearch"
            ></el-input>
            <el-select
              v-model="filterGenre"
              placeholder="选择电影类型"
              size="small"
              style="width: 150px; margin-right: 10px;"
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
            <el-button type="primary" size="small" @click="handleSearch">
              <template #icon>
                <el-icon><Search /></el-icon>
              </template>
              搜索
            </el-button>
            <el-button type="success" size="small" @click="showAddMovieDialog">
              <template #icon>
                <el-icon><Plus /></el-icon>
              </template>
              新增电影
            </el-button>
          </div>
        </div>
        
        <!-- 电影列表 -->
        <el-card shadow="hover" class="movies-card">
          <div class="table-container">
            <el-table
              :data="movies"
              style="width: 100%"
              border
              stripe
              :loading="loading"
            >
              <el-table-column prop="id" label="电影ID" width="120">
                <template #default="scope">
                  <span class="movie-id">{{ scope.row.id }}</span>
                </template>
              </el-table-column>
              <el-table-column label="电影海报" width="120">
                <template #default="scope">
                  <img
                    :src="scope.row.poster_url ? '/api/v1/proxy/image/?url=' + encodeURIComponent(scope.row.poster_url) : 'https://via.placeholder.com/100x150?text=No+Image'"
                    alt="电影海报"
                    class="movie-poster-small"
                  >
                </template>
              </el-table-column>
              <el-table-column prop="title" label="电影标题" width="200">
                <template #default="scope">
                  <span class="movie-title">{{ scope.row.title }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="director" label="导演" width="150"></el-table-column>
              <el-table-column prop="actors" label="主演" width="200">
                <template #default="scope">
                  <span>{{ scope.row.actors.join(', ') }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="genre" label="类型" width="120"></el-table-column>
              <el-table-column prop="release_year" label="上映年份" width="100"></el-table-column>
              <el-table-column prop="average_rating" label="平均评分" width="100">
                <template #default="scope">
                  <el-rate :model-value="scope.row.average_rating / 2" disabled show-score text-color="#ff9900" score-template="{value}"></el-rate>
                </template>
              </el-table-column>
              <el-table-column prop="rating_count" label="评分人数" width="100"></el-table-column>
              <el-table-column prop="popularity" label="热度" width="100">
                <template #default="scope">
                  <el-progress :percentage="scope.row.popularity" :format="() => scope.row.popularity" size="small"></el-progress>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="180" fixed="right">
                <template #default="scope">
                  <el-button
                    type="primary"
                    size="small"
                    @click="showMovieDetail(scope.row)"
                    style="margin-right: 5px;"
                  >
                    <template #icon>
                      <el-icon><View /></el-icon>
                    </template>
                    查看
                  </el-button>
                  <el-button
                    type="warning"
                    size="small"
                    @click="editMovie(scope.row)"
                    style="margin-right: 5px;"
                  >
                    <template #icon>
                      <el-icon><Edit /></el-icon>
                    </template>
                    编辑
                  </el-button>
                  <el-button
                    type="danger"
                    size="small"
                    @click="deleteMovie(scope.row.id)"
                  >
                    <template #icon>
                      <el-icon><Delete /></el-icon>
                    </template>
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
          
          <!-- 分页 -->
          <div class="pagination-container">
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
        </el-card>
        
        <!-- 新增/编辑电影对话框 -->
        <el-dialog
          v-model="movieDialogVisible"
          :title="isEditMode ? '编辑电影' : '新增电影'"
          width="800px"
        >
          <el-form :model="movieForm" :rules="movieRules" ref="movieFormRef" label-width="120px">
            <el-form-item label="电影标题" prop="title">
              <el-input v-model="movieForm.title" placeholder="请输入电影标题"></el-input>
            </el-form-item>
            <el-form-item label="导演" prop="director">
              <el-input v-model="movieForm.director" placeholder="请输入导演"></el-input>
            </el-form-item>
            <el-form-item label="主演" prop="actors">
              <el-input
                v-model="movieForm.actors"
                placeholder="请输入主演，多个主演用逗号分隔"
              ></el-input>
            </el-form-item>
            <el-form-item label="类型" prop="genre">
              <el-select
                v-model="movieForm.genre"
                placeholder="请选择电影类型"
                multiple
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
            <el-form-item label="上映年份" prop="release_year">
              <el-input-number v-model="movieForm.release_year" :min="1800" :max="new Date().getFullYear() + 5" placeholder="请输入上映年份"></el-input-number>
            </el-form-item>
            <el-form-item label="海报URL" prop="poster_url">
              <el-input v-model="movieForm.poster_url" placeholder="请输入海报URL"></el-input>
            </el-form-item>
            <el-form-item label="简介" prop="synopsis">
              <el-input v-model="movieForm.synopsis" type="textarea" :rows="4" placeholder="请输入电影简介"></el-input>
            </el-form-item>
            <el-form-item label="时长(分钟)" prop="duration">
              <el-input-number v-model="movieForm.duration" :min="1" :max="300" placeholder="请输入电影时长"></el-input-number>
            </el-form-item>
            <el-form-item label="国家" prop="country">
              <el-input v-model="movieForm.country" placeholder="请输入国家"></el-input>
            </el-form-item>
            <el-form-item label="语言" prop="language">
              <el-input v-model="movieForm.language" placeholder="请输入语言"></el-input>
            </el-form-item>
          </el-form>
          <template #footer>
            <span class="dialog-footer">
              <el-button @click="movieDialogVisible = false">取消</el-button>
              <el-button type="primary" @click="handleSaveMovie">确定</el-button>
            </span>
          </template>
        </el-dialog>
        
        <!-- 电影详情对话框 -->
        <el-dialog
          v-model="movieDetailDialogVisible"
          title="电影详情"
          width="1000px"
        >
          <div v-if="selectedMovie" class="movie-detail-content">
            <div class="movie-detail-header">
              <img
                :src="selectedMovie.poster_url ? '/api/v1/proxy/image/?url=' + encodeURIComponent(selectedMovie.poster_url) : 'https://via.placeholder.com/300x450?text=No+Image'"
                alt="电影海报"
                class="movie-poster-large"
              >
              <div class="movie-detail-info">
                <h2>{{ selectedMovie.title }}</h2>
                <div class="movie-detail-meta">
                  <span class="meta-item">{{ selectedMovie.director }}</span>
                  <span class="meta-divider">|</span>
                  <span class="meta-item">{{ selectedMovie.release_year }}</span>
                  <span class="meta-divider">|</span>
                  <span class="meta-item">{{ selectedMovie.genre.join('/') }}</span>
                  <span class="meta-divider">|</span>
                  <span class="meta-item">{{ selectedMovie.duration }} 分钟</span>
                </div>
                <div class="movie-detail-rating">
                  <el-rate :model-value="selectedMovie.average_rating / 2" disabled show-score text-color="#ff9900" score-template="{value}" size="large"></el-rate>
                  <span class="rating-count">({{ selectedMovie.rating_count }} 人评分)</span>
                </div>
                <div class="movie-detail-actors">
                  <h4>主演:</h4>
                  <span>{{ selectedMovie.actors.join(', ') }}</span>
                </div>
                <div class="movie-detail-country">
                  <h4>国家:</h4>
                  <span>{{ selectedMovie.country }}</span>
                </div>
                <div class="movie-detail-language">
                  <h4>语言:</h4>
                  <span>{{ selectedMovie.language }}</span>
                </div>
                <div class="movie-detail-popularity">
                  <h4>热度:</h4>
                  <el-progress :percentage="selectedMovie.popularity" :format="() => selectedMovie.popularity"></el-progress>
                </div>
              </div>
            </div>
            <div class="movie-detail-synopsis">
              <h3>剧情简介</h3>
              <p>{{ selectedMovie.synopsis }}</p>
            </div>
          </div>
        </el-dialog>
      </el-main>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'
import { User, VideoPlay, DataAnalysis, Monitor, SwitchButton, ArrowDown, Search, Plus, View, Delete, Edit } from '@element-plus/icons-vue'

const router = useRouter()

// 管理员信息
const adminInfo = ref(JSON.parse(localStorage.getItem('adminInfo') || '{}'))
const activeMenu = ref('movies')
const loading = ref(false)
const movies = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)
const searchQuery = ref('')
const filterGenre = ref('')

// 新增/编辑电影对话框
const movieDialogVisible = ref(false)
const isEditMode = ref(false)
const movieFormRef = ref()
const movieForm = reactive({
  title: '',
  director: '',
  actors: '',
  genre: [],
  release_year: new Date().getFullYear(),
  poster_url: '',
  synopsis: '',
  duration: 0,
  country: '',
  language: ''
})

const movieRules = {
  title: [
    { required: true, message: '请输入电影标题', trigger: 'blur' }
  ],
  director: [
    { required: true, message: '请输入导演', trigger: 'blur' }
  ],
  actors: [
    { required: true, message: '请输入主演', trigger: 'blur' }
  ],
  genre: [
    { required: true, message: '请选择电影类型', trigger: 'change' }
  ],
  release_year: [
    { required: true, message: '请输入上映年份', trigger: 'blur' }
  ],
  synopsis: [
    { required: true, message: '请输入电影简介', trigger: 'blur' }
  ],
  duration: [
    { required: true, message: '请输入电影时长', trigger: 'blur' }
  ]
}

// 电影详情对话框
const movieDetailDialogVisible = ref(false)
const selectedMovie = ref(null)

// 获取电影列表
const getMovies = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    
    // 添加搜索条件
    if (searchQuery.value) {
      params.keyword = searchQuery.value
    }
    
    // 添加类型筛选
    if (filterGenre.value) {
      params.genre = filterGenre.value
    }
    
    const response = await axios.get('/api/v1/admins/movies', { params })
    if (response.data.code === 200) {
      movies.value = response.data.data.movies
      total.value = response.data.data.total
    } else {
      ElMessage.error(response.data.message || '获取电影列表失败')
    }
  } catch (error) {
    console.error('获取电影列表错误:', error)
    ElMessage.error('获取电影列表失败，请检查网络')
  } finally {
    loading.value = false
  }
}

// 处理搜索
const handleSearch = () => {
  currentPage.value = 1
  getMovies()
}

// 处理分页大小变化
const handleSizeChange = (newSize) => {
  pageSize.value = newSize
  getMovies()
}

// 处理当前页码变化
const handleCurrentChange = (newPage) => {
  currentPage.value = newPage
  getMovies()
}

// 显示新增电影对话框
const showAddMovieDialog = () => {
  isEditMode.value = false
  movieDialogVisible.value = true
  // 重置表单
  if (movieFormRef.value) {
    movieFormRef.value.resetFields()
  }
  Object.assign(movieForm, {
    title: '',
    director: '',
    actors: '',
    genre: [],
    release_year: new Date().getFullYear(),
    poster_url: '',
    synopsis: '',
    duration: 0,
    country: '',
    language: ''
  })
}

// 编辑电影
const editMovie = (movie) => {
  isEditMode.value = true
  movieDialogVisible.value = true
  // 填充表单数据
  Object.assign(movieForm, {
    title: movie.title,
    director: movie.director,
    actors: movie.actors.join(', '),
    genre: movie.genre,
    release_year: movie.release_year,
    poster_url: movie.poster_url,
    synopsis: movie.synopsis,
    duration: movie.duration,
    country: movie.country,
    language: movie.language
  })
  // 保存电影ID
  movieForm.id = movie.id
}

// 处理保存电影
const handleSaveMovie = async () => {
  if (!movieFormRef.value) return
  
  await movieFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        // 处理演员数组
        const formData = {
          ...movieForm,
          actors: movieForm.actors.split(',').map(actor => actor.trim())
        }
        
        let response
        if (isEditMode.value) {
          // 编辑电影
          response = await axios.put(`/api/v1/admins/movies/${movieForm.id}`, formData)
        } else {
          // 新增电影
          response = await axios.post('/api/v1/admins/movies', formData)
        }
        
        if (response.data.code === 200) {
          ElMessage.success(isEditMode.value ? '编辑电影成功' : '新增电影成功')
          movieDialogVisible.value = false
          getMovies()
        } else {
          ElMessage.error(response.data.message || (isEditMode.value ? '编辑电影失败' : '新增电影失败'))
        }
      } catch (error) {
        console.error(isEditMode.value ? '编辑电影错误:' : '新增电影错误:', error)
        ElMessage.error(isEditMode.value ? '编辑电影失败，请检查网络' : '新增电影失败，请检查网络')
      }
    }
  })
}

// 显示电影详情
const showMovieDetail = (movie) => {
  selectedMovie.value = movie
  movieDetailDialogVisible.value = true
}

// 删除电影
const deleteMovie = async (movieId) => {
  await ElMessageBox.confirm('确定要删除该电影吗？此操作不可恢复。', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      const response = await axios.delete(`/api/v1/admins/movies/${movieId}`)
      if (response.data.code === 200) {
        // 从列表中移除该电影
        movies.value = movies.value.filter(movie => movie.id !== movieId)
        total.value--
        ElMessage.success('删除电影成功')
      } else {
        ElMessage.error(response.data.message || '删除电影失败')
      }
    } catch (error) {
      console.error('删除电影错误:', error)
      ElMessage.error('删除电影失败，请检查网络')
    }
  }).catch(() => {
    // 取消操作
  })
}

// 退出登录
const handleLogout = () => {
  localStorage.removeItem('adminToken')
  localStorage.removeItem('adminInfo')
  axios.defaults.headers.common['Authorization'] = ''
  ElMessage.success('退出登录成功')
  router.push('/admin/login')
}

// 组件挂载时获取数据
onMounted(() => {
  getMovies()
})
</script>

<style scoped>
.admin-movies-container {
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
  flex-wrap: wrap;
  gap: 10px;
}

.main-header h1 {
  margin: 0;
  font-size: 24px;
  font-weight: bold;
  color: #333;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.movies-card {
  margin-bottom: 20px;
}

.table-container {
  margin-bottom: 20px;
  overflow-x: auto;
}

.pagination-container {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}

.movie-id {
  font-family: 'Courier New', Courier, monospace;
  font-size: 12px;
  color: #909399;
}

.movie-poster-small {
  width: 80px;
  height: 120px;
  object-fit: cover;
  border-radius: 4px;
}

.movie-title {
  font-weight: bold;
}

.dialog-footer {
  text-align: right;
}

/* 电影详情样式 */
.movie-detail-content {
  margin-top: 20px;
}

.movie-detail-header {
  display: flex;
  gap: 30px;
  margin-bottom: 30px;
}

.movie-poster-large {
  width: 300px;
  height: 450px;
  object-fit: cover;
  border-radius: 8px;
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
}

.movie-detail-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.movie-detail-info h2 {
  margin: 0;
  font-size: 28px;
  font-weight: bold;
}

.movie-detail-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #666;
  flex-wrap: wrap;
}

.meta-divider {
  color: #999;
}

.movie-detail-rating {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-top: 10px;
}

.rating-count {
  font-size: 16px;
  color: #909399;
}

.movie-detail-actors, .movie-detail-country, .movie-detail-language, .movie-detail-popularity {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.movie-detail-actors h4, .movie-detail-country h4, .movie-detail-language h4, .movie-detail-popularity h4 {
  margin: 0;
  font-size: 16px;
  font-weight: bold;
}

.movie-detail-synopsis {
  margin-top: 30px;
}

.movie-detail-synopsis h3 {
  margin: 0 0 15px 0;
  font-size: 20px;
  font-weight: bold;
}

.movie-detail-synopsis p {
  line-height: 1.8;
  color: #333;
  font-size: 16px;
}
</style>