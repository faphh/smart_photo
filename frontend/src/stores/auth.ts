import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { UserResponse } from '@/api/types'
import { authApi } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<UserResponse | null>(null)
  const token = ref<string | null>(localStorage.getItem('token'))
  const isAuthenticated = computed(() => !!token.value)

  async function login(email: string, password: string) {
    const res = await authApi.login({ email, password })
    token.value = res.data.data.token
    user.value = res.data.data.user
    localStorage.setItem('token', res.data.data.token)
    localStorage.setItem('user', JSON.stringify(res.data.data.user))
  }

  async function register(email: string, password: string, nickname?: string) {
    const res = await authApi.register({ email, password, nickname })
    token.value = res.data.data.token
    localStorage.setItem('token', res.data.data.token)
    // Fetch full user info after registration
    await fetchUser()
  }

  async function fetchUser() {
    try {
      const res = await authApi.getMe()
      user.value = res.data.data
      localStorage.setItem('user', JSON.stringify(res.data.data))
    } catch {
      logout()
    }
  }

  function logout() {
    user.value = null
    token.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  // Restore user from localStorage on init
  const saved = localStorage.getItem('user')
  if (saved && token.value) {
    try { user.value = JSON.parse(saved) } catch { /* ignore */ }
  }

  return { user, token, isAuthenticated, login, register, fetchUser, logout }
})
