import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
})

// 请求拦截：携带登录 token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('mk-token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// 响应拦截 — 把后端错误信息转成可读文字
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    // 401 未登录 → 跳转登录页
    if (error.response?.status === 401) {
      localStorage.removeItem('mk-token')
      if (!window.location.pathname.startsWith('/login')) {
        window.location.href = '/login'
      }
    }

    let message = '请求失败'
    const detail = error.response?.data?.detail
    if (typeof detail === 'string') {
      message = detail
    } else if (Array.isArray(detail)) {
      message = detail.map(e => e.msg).join('; ')
    } else if (detail && typeof detail === 'object') {
      try { message = JSON.stringify(detail) } catch { message = '数据格式错误' }
    } else if (error.message) {
      message = error.message
    }
    console.error('API Error:', message)
    return Promise.reject(new Error(message))
  }
)

export default api
