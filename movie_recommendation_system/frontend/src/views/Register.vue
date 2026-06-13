<template>
  <div class="register-container">
    <el-card class="register-card" shadow="hover">
      <template #header>
        <div class="register-header">
          <h2>智能媒体内容推荐与生成平台</h2>
          <p>创建您的账户</p>
        </div>
      </template>
      <el-form :model="registerForm" :rules="registerRules" ref="registerFormRef" label-width="0px" class="register-form">
        <el-form-item prop="username">
          <el-input
            v-model="registerForm.username"
            placeholder="请输入用户名"
            prefix-icon="User"
            clearable
          ></el-input>
        </el-form-item>
        <el-form-item prop="email">
          <el-input
            v-model="registerForm.email"
            type="email"
            placeholder="请输入邮箱"
            prefix-icon="Message"
            clearable
          ></el-input>
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="registerForm.password"
            type="password"
            placeholder="请输入密码"
            prefix-icon="Lock"
            show-password
            clearable
          ></el-input>
        </el-form-item>
        <el-form-item prop="password2">
          <el-input
            v-model="registerForm.password2"
            type="password"
            placeholder="请确认密码"
            prefix-icon="Lock"
            show-password
            clearable
          ></el-input>
        </el-form-item>
        <el-form-item prop="interest_tags" class="interest-tags-item">
          <div class="interest-tags-label">选择您感兴趣的电影类型：</div>
          <el-select
            v-model="registerForm.interest_tags"
            multiple
            placeholder="请选择"
            collapse-tags
            clearable
            style="width: 100%"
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
        <el-form-item class="register-button-item">
          <el-button
            type="primary"
            :loading="loading"
            @click="handleRegister"
            round
            size="large"
            block
          >
            注册
          </el-button>
        </el-form-item>
        <div class="register-footer">
          <span>已有账户？</span>
          <router-link to="/login" class="login-link">立即登录</router-link>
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
const registerFormRef = ref()
const loading = ref(false)

const registerForm = reactive({
  username: '',
  email: '',
  password: '',
  password2: '',
  interest_tags: []
})

const registerRules = {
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
        if (value !== registerForm.password) {
          callback(new Error('两次输入密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ],
  interest_tags: [
    {
      required: true,
      validator: (rule, value, callback) => {
        if (!value || value.length === 0) {
          callback(new Error('请至少选择一个感兴趣的电影类型'))
        } else {
          callback()
        }
      },
      trigger: 'change'
    }
  ]
}

const handleRegister = async () => {
  if (!registerFormRef.value) return
  
  try {
    await registerFormRef.value.validate()
    loading.value = true
    const response = await axios.post('/api/v1/users/register/', registerForm)
    if (response.data.code === 200) {
      ElMessage.success('注册成功，请登录')
      router.push('/login')
    } else {
      ElMessage.error(response.data.message || '注册失败')
    }
  } catch (error) {
    if (error.name === 'ValidationError') {
      // 表单验证失败，Element Plus会自动显示错误信息
      return
    }
    console.error('注册错误:', error)
    ElMessage.error('注册失败，请检查网络或输入信息')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.register-card {
  width: 100%;
  max-width: 450px;
  border-radius: 10px;
  overflow: hidden;
}

.register-header {
  text-align: center;
  margin-bottom: 20px;
}

.register-header h2 {
  color: #333;
  margin-bottom: 10px;
  font-size: 24px;
}

.register-header p {
  color: #666;
  font-size: 14px;
}

.register-form {
  padding: 0 20px;
}

.interest-tags-item {
  margin-bottom: 20px;
}

.interest-tags-label {
  display: block;
  margin-bottom: 10px;
  color: #666;
  font-size: 14px;
}

.register-button-item {
  margin-top: 20px;
}

.register-footer {
  text-align: center;
  margin-top: 20px;
  color: #666;
  font-size: 14px;
}

.login-link {
  color: #409eff;
  margin-left: 5px;
  text-decoration: none;
}

.login-link:hover {
  text-decoration: underline;
}
</style>