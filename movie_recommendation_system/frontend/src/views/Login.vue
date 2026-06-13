<template>
  <div class="login-container">
    <el-card class="login-card" shadow="hover">
      <template #header>
        <div class="login-header">
          <h2>智能媒体内容推荐与生成平台</h2>
          <p>登录您的账户</p>
        </div>
      </template>
      <el-form :model="loginForm" :rules="loginRules" ref="loginFormRef" label-width="0px" class="login-form">
        <el-form-item prop="username">
          <el-input
            v-model="loginForm.username"
            placeholder="请输入用户名"
            prefix-icon="User"
            clearable
          ></el-input>
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="请输入密码"
            prefix-icon="Lock"
            show-password
            clearable
          ></el-input>
        </el-form-item>
        <el-form-item class="login-button-item">
          <el-button
            type="primary"
            :loading="loading"
            @click="handleLogin"
            round
            size="large"
            block
          >
            登录
          </el-button>
        </el-form-item>
        <div class="login-footer">
          <span>还没有账户？</span>
          <router-link to="/register" class="register-link">立即注册</router-link>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const loginFormRef = ref()
const loading = ref(false)

const loginForm = reactive({
  username: '',
  password: ''
})

const loginRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 8, message: '密码长度不能少于8位', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!loginFormRef.value) return
  
  try {
    console.log('开始登录，表单数据:', loginForm)
    
    // 清除localStorage中的无效令牌，避免发送无效的Authorization头
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
    // 清除axios默认headers中的Authorization
    delete axios.defaults.headers.common['Authorization']
    console.log('已清除localStorage中的无效令牌和Authorization头')
    
    await loginFormRef.value.validate()
    console.log('表单验证通过')
    
    loading.value = true
    console.log('发送登录请求到:', '/api/v1/users/login/')
    
    const response = await axios.post('/api/v1/users/login/', loginForm)
    console.log('登录请求响应:', response)
    console.log('响应状态码:', response.status)
    console.log('响应数据:', response.data)
    
    if (response.data.code === 200) {
        // 保存token和用户信息到localStorage
        localStorage.setItem('token', response.data.data.token)
        localStorage.setItem('userInfo', JSON.stringify(response.data.data.userInfo))
        
        // 设置axios默认headers
        axios.defaults.headers.common['Authorization'] = `Bearer ${response.data.data.token}`
        
        console.log('登录成功，token已保存:', response.data.data.token)
        console.log('axios默认headers已更新:', axios.defaults.headers.common)
        
        ElMessage.success('登录成功')
        router.push('/home')
    } else {
      console.error('登录失败，服务器返回错误:', response.data)
      ElMessage.error(response.data.message || '登录失败')
    }
  } catch (error) {
    console.error('登录错误捕获:', error)
    console.error('错误名称:', error.name)
    console.error('错误信息:', error.message)
    console.error('错误响应:', error.response)
    
    if (error.name === 'ValidationError') {
      // 表单验证失败，Element Plus会自动显示错误信息
      console.log('表单验证失败')
      return
    }
    
    if (error.response) {
      // 服务器返回错误
      console.error('服务器返回错误状态:', error.response.status)
      console.error('服务器返回错误数据:', error.response.data)
      ElMessage.error(error.response.data.message || '登录失败，请检查账号密码')
    } else if (error.request) {
      // 请求已发送但没有收到响应
      console.error('网络请求失败，没有收到响应')
      ElMessage.error('网络连接失败，请检查网络')
    } else {
      // 其他错误
      console.error('登录过程中发生错误:', error.message)
      ElMessage.error('登录失败，请稍后重试')
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.login-card {
  width: 100%;
  max-width: 400px;
  border-radius: 10px;
  overflow: hidden;
}

.login-header {
  text-align: center;
  margin-bottom: 20px;
}

.login-header h2 {
  color: #333;
  margin-bottom: 10px;
  font-size: 24px;
}

.login-header p {
  color: #666;
  font-size: 14px;
}

.login-form {
  padding: 0 20px;
}

.login-button-item {
  margin-top: 20px;
}

.login-footer {
  text-align: center;
  margin-top: 20px;
  color: #666;
  font-size: 14px;
}

.register-link {
  color: #409eff;
  margin-left: 5px;
  text-decoration: none;
}

.register-link:hover {
  text-decoration: underline;
}
</style>