import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import App from './App.vue'
import router from './router'
import axios from 'axios'

const app = createApp(App)

app.use(ElementPlus)
app.use(router)

// 配置axios默认值
axios.defaults.baseURL = ''

// 添加请求拦截器，自动带上认证token
axios.interceptors.request.use(config => {
  const token = typeof localStorage !== 'undefined' ? localStorage.getItem('token') : null
  if (token) {
    // 确保Authorization头被正确设置，覆盖可能存在的旧值
    config.headers.Authorization = `Bearer ${token}`
    console.log('请求头添加token:', token)
  } else {
    console.log('没有找到token')
  }
  // 确保请求头中没有多余的空格或格式问题
  config.headers.Authorization = config.headers.Authorization || ''
  return config
}, error => {
  return Promise.reject(error)
})

app.config.globalProperties.$axios = axios

app.mount('#app')