<template>
  <div class="admin-users-container">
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
          <el-menu-item index="users">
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
          <h1>用户管理</h1>
          <div class="header-actions">
            <el-input
              v-model="searchQuery"
              placeholder="搜索用户名或邮箱"
              prefix-icon="Search"
              clearable
              size="small"
              style="width: 300px; margin-right: 10px;"
              @keyup.enter="handleSearch"
            ></el-input>
            <el-select
              v-model="filterStatus"
              placeholder="选择用户状态"
              size="small"
              style="width: 150px; margin-right: 10px;"
              clearable
              @change="handleSearch"
            >
              <el-option label="活跃" value="active"></el-option>
              <el-option label="禁用" value="disabled"></el-option>
            </el-select>
            <el-button type="primary" size="small" @click="handleSearch">
              <template #icon>
                <el-icon><Search /></el-icon>
              </template>
              搜索
            </el-button>
            <el-button type="success" size="small" @click="showAddUserDialog">
              <template #icon>
                <el-icon><Plus /></el-icon>
              </template>
              新增用户
            </el-button>
          </div>
        </div>
        
        <!-- 用户列表 -->
        <el-card shadow="hover" class="users-card">
          <div class="table-container">
            <el-table
              :data="users"
              style="width: 100%"
              border
              stripe
              :loading="loading"
            >
              <el-table-column prop="id" label="用户ID" width="180">
                <template #default="scope">
                  <span class="user-id">{{ scope.row.id }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="username" label="用户名" width="180">
                <template #default="scope">
                  <div class="user-info">
                    <el-avatar :size="32" :src="scope.row.avatar || ''">{{ scope.row.username?.charAt(0) || 'U' }}</el-avatar>
                    <span class="username">{{ scope.row.username }}</span>
                  </div>
                </template>
              </el-table-column>
              <el-table-column prop="email" label="邮箱" width="220"></el-table-column>
              <el-table-column prop="registration_date" label="注册日期" width="180"></el-table-column>
              <el-table-column prop="last_login" label="最后登录" width="180"></el-table-column>
              <el-table-column prop="status" label="状态" width="100">
                <template #default="scope">
                  <el-tag :type="scope.row.status === 'active' ? 'success' : 'danger'" size="small">
                    {{ scope.row.status === 'active' ? '活跃' : '禁用' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="interest_tags" label="兴趣标签" width="200">
                <template #default="scope">
                  <el-tag v-for="tag in scope.row.interest_tags" :key="tag" size="small" effect="plain">{{ tag }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="role" label="角色" width="100">
                <template #default="scope">
                  <el-tag :type="scope.row.role === 'admin' ? 'primary' : 'info'" size="small">
                    {{ scope.row.role === 'admin' ? '管理员' : '用户' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="200" fixed="right">
                <template #default="scope">
                  <el-button
                    type="primary"
                    size="small"
                    @click="showUserDetail(scope.row)"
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
                    @click="toggleUserStatus(scope.row)"
                    style="margin-right: 5px;"
                  >
                    <template #icon>
                      <el-icon><SwitchButton /></el-icon>
                    </template>
                    {{ scope.row.status === 'active' ? '禁用' : '启用' }}
                  </el-button>
                  <el-button
                    type="danger"
                    size="small"
                    @click="deleteUser(scope.row.id)"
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
        
        <!-- 新增用户对话框 -->
        <el-dialog
          v-model="addUserDialogVisible"
          title="新增用户"
          width="600px"
        >
          <el-form :model="addUserForm" :rules="addUserRules" ref="addUserFormRef" label-width="120px">
            <el-form-item label="用户名" prop="username">
              <el-input v-model="addUserForm.username" placeholder="请输入用户名"></el-input>
            </el-form-item>
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="addUserForm.email" placeholder="请输入邮箱"></el-input>
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input v-model="addUserForm.password" type="password" placeholder="请输入密码"></el-input>
            </el-form-item>
            <el-form-item label="确认密码" prop="password2">
              <el-input v-model="addUserForm.password2" type="password" placeholder="请确认密码"></el-input>
            </el-form-item>
            <el-form-item label="角色" prop="role">
              <el-select v-model="addUserForm.role" placeholder="请选择角色">
                <el-option label="用户" value="user"></el-option>
                <el-option label="管理员" value="admin"></el-option>
              </el-select>
            </el-form-item>
            <el-form-item label="状态" prop="status">
              <el-select v-model="addUserForm.status" placeholder="请选择状态">
                <el-option label="活跃" value="active"></el-option>
                <el-option label="禁用" value="disabled"></el-option>
              </el-select>
            </el-form-item>
            <el-form-item label="兴趣标签" prop="interest_tags">
              <el-select
                v-model="addUserForm.interest_tags"
                multiple
                placeholder="请选择兴趣标签"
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
          </el-form>
          <template #footer>
            <span class="dialog-footer">
              <el-button @click="addUserDialogVisible = false">取消</el-button>
              <el-button type="primary" @click="handleAddUser">确定</el-button>
            </span>
          </template>
        </el-dialog>
        
        <!-- 用户详情对话框 -->
        <el-dialog
          v-model="userDetailDialogVisible"
          title="用户详情"
          width="800px"
        >
          <div v-if="selectedUser" class="user-detail-content">
            <el-descriptions title="基本信息" :column="2" border>
              <el-descriptions-item label="用户ID">{{ selectedUser.id }}</el-descriptions-item>
              <el-descriptions-item label="用户名">{{ selectedUser.username }}</el-descriptions-item>
              <el-descriptions-item label="邮箱">{{ selectedUser.email }}</el-descriptions-item>
              <el-descriptions-item label="注册日期">{{ selectedUser.registration_date }}</el-descriptions-item>
              <el-descriptions-item label="最后登录">{{ selectedUser.last_login }}</el-descriptions-item>
              <el-descriptions-item label="状态">
                <el-tag :type="selectedUser.status === 'active' ? 'success' : 'danger'">
                  {{ selectedUser.status === 'active' ? '活跃' : '禁用' }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="角色">
                <el-tag :type="selectedUser.role === 'admin' ? 'primary' : 'info'">
                  {{ selectedUser.role === 'admin' ? '管理员' : '用户' }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="兴趣标签">
                <el-tag v-for="tag in selectedUser.interest_tags" :key="tag" size="small" effect="plain" style="margin-right: 5px;">{{ tag }}</el-tag>
              </el-descriptions-item>
            </el-descriptions>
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
import { User, VideoPlay, DataAnalysis, Monitor, SwitchButton, ArrowDown, Search, Plus, View, Delete } from '@element-plus/icons-vue'

const router = useRouter()

// 管理员信息
const adminInfo = ref(JSON.parse(localStorage.getItem('adminInfo') || '{}'))
const activeMenu = ref('users')
const loading = ref(false)
const users = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)
const searchQuery = ref('')
const filterStatus = ref('')

// 新增用户对话框
const addUserDialogVisible = ref(false)
const addUserFormRef = ref()
const addUserForm = reactive({
  username: '',
  email: '',
  password: '',
  password2: '',
  role: 'user',
  status: 'active',
  interest_tags: []
})

const addUserRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 8, message: '密码长度不能少于8位', trigger: 'blur' }
  ],
  password2: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== addUserForm.password) {
          callback(new Error('两次输入密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

// 用户详情对话框
const userDetailDialogVisible = ref(false)
const selectedUser = ref(null)

// 获取用户列表
const getUsers = async () => {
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
    
    // 添加状态筛选
    if (filterStatus.value) {
      params.status = filterStatus.value
    }
    
    const response = await axios.get('/api/v1/admins/users', { params })
    if (response.data.code === 200) {
      users.value = response.data.data.users
      total.value = response.data.data.total
    } else {
      ElMessage.error(response.data.message || '获取用户列表失败')
    }
  } catch (error) {
    console.error('获取用户列表错误:', error)
    ElMessage.error('获取用户列表失败，请检查网络')
  } finally {
    loading.value = false
  }
}

// 处理搜索
const handleSearch = () => {
  currentPage.value = 1
  getUsers()
}

// 处理分页大小变化
const handleSizeChange = (newSize) => {
  pageSize.value = newSize
  getUsers()
}

// 处理当前页码变化
const handleCurrentChange = (newPage) => {
  currentPage.value = newPage
  getUsers()
}

// 显示新增用户对话框
const showAddUserDialog = () => {
  addUserDialogVisible.value = true
  // 重置表单
  if (addUserFormRef.value) {
    addUserFormRef.value.resetFields()
  }
  Object.assign(addUserForm, {
    username: '',
    email: '',
    password: '',
    password2: '',
    role: 'user',
    status: 'active',
    interest_tags: []
  })
}

// 处理新增用户
const handleAddUser = async () => {
  if (!addUserFormRef.value) return
  
  await addUserFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        const response = await axios.post('/api/v1/admins/users', addUserForm)
        if (response.data.code === 200) {
          ElMessage.success('新增用户成功')
          addUserDialogVisible.value = false
          getUsers()
        } else {
          ElMessage.error(response.data.message || '新增用户失败')
        }
      } catch (error) {
        console.error('新增用户错误:', error)
        ElMessage.error('新增用户失败，请检查网络')
      }
    }
  })
}

// 显示用户详情
const showUserDetail = (user) => {
  selectedUser.value = user
  userDetailDialogVisible.value = true
}

// 切换用户状态
const toggleUserStatus = async (user) => {
  try {
    const newStatus = user.status === 'active' ? 'disabled' : 'active'
    const response = await axios.patch(`/api/v1/admins/users/${user.id}/status`, {
      status: newStatus
    })
    if (response.data.code === 200) {
      user.status = newStatus
      ElMessage.success(`用户已${newStatus === 'active' ? '启用' : '禁用'}`)
    } else {
      ElMessage.error(response.data.message || '切换用户状态失败')
    }
  } catch (error) {
    console.error('切换用户状态错误:', error)
    ElMessage.error('切换用户状态失败，请检查网络')
  }
}

// 删除用户
const deleteUser = async (userId) => {
  await ElMessageBox.confirm('确定要删除该用户吗？此操作不可恢复。', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      const response = await axios.delete(`/api/v1/admins/users/${userId}`)
      if (response.data.code === 200) {
        // 从列表中移除该用户
        users.value = users.value.filter(user => user.id !== userId)
        total.value--
        ElMessage.success('删除用户成功')
      } else {
        ElMessage.error(response.data.message || '删除用户失败')
      }
    } catch (error) {
      console.error('删除用户错误:', error)
      ElMessage.error('删除用户失败，请检查网络')
    }
  }).catch(() => {
    // 取消操作
  })
}

// 组件挂载时获取数据
onMounted(() => {
  getUsers()
})
</script>

<style scoped>
.admin-users-container {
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

.users-card {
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

.user-id {
  font-family: 'Courier New', Courier, monospace;
  font-size: 12px;
  color: #909399;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.username {
  font-weight: bold;
}

.user-detail-content {
  margin-top: 20px;
}

.dialog-footer {
  text-align: right;
}
</style>