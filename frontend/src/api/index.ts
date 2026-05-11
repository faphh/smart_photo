import axios from 'axios'
import type { ApiResponse } from './types'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

// Request interceptor — attach JWT token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor — handle errors globally
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    } else {
      const msg = error.response?.data?.message || error.message
      ElMessage.error(msg)
    }
    return Promise.reject(error)
  }
)

export default api

// Re-export all API modules
export * from './auth'
export * from './sessions'
export * from './images'
