import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue')
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue')
  },
  {
    path: '/home',
    name: 'Home',
    component: () => import('../views/Home.vue')
  },
  {
    path: '/movie/:id',
    name: 'MovieDetail',
    component: () => import('../views/MovieDetail.vue')
  },
  {
    path: '/search',
    name: 'Search',
    component: () => import('../views/Search.vue')
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('../views/Profile.vue')
  },
  {
    path: '/history',
    name: 'History',
    component: () => import('../views/History.vue')
  },
  {
    path: '/favorites',
    name: 'Favorites',
    component: () => import('../views/Favorites.vue')
  },
  {
    path: '/admin/dashboard',
    name: 'AdminDashboard',
    component: () => import('../views/admin/Dashboard.vue')
  },
  {
    path: '/admin/users',
    name: 'AdminUsers',
    component: () => import('../views/admin/Users.vue')
  },
  {
    path: '/admin/movies',
    name: 'AdminMovies',
    component: () => import('../views/admin/Movies.vue')
  },
  {
    path: '/admin/monitor',
    name: 'AdminMonitor',
    component: () => import('../views/admin/Monitor.vue')
  },
  {
    path: '/',
    redirect: '/login'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const userInfo = JSON.parse(localStorage.getItem('userInfo') || '{}')
  
  // 不需要登录的页面
  const publicPages = ['/login', '/register']
  const isPublic = publicPages.includes(to.path)
  
  // 管理员页面
  const adminPages = ['/admin/dashboard', '/admin/users', '/admin/movies', '/admin/monitor']
  const isAdminPage = adminPages.includes(to.path)
  
  if (!isPublic && !token) {
    // 非公共页面且没有token，重定向到登录页
    next('/login')
  } else if (isAdminPage) {
    // 管理员页面需要验证管理员权限
    if (userInfo.user_type === 'admin') {
      next()
    } else {
      // 非管理员用户，重定向到首页
      next('/home')
    }
  } else {
    next()
  }
})

export default router