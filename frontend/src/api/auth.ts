import api from './index'
import type { ApiResponse, RegisterRequest, LoginRequest, LoginData, UserResponse } from './types'

export const authApi = {
  register(data: RegisterRequest) {
    return api.post<ApiResponse<{ id: string; email: string; nickname: string; credits: number; token: string }>>('/auth/register', data)
  },

  login(data: LoginRequest) {
    return api.post<ApiResponse<LoginData>>('/auth/login', data)
  },

  getMe() {
    return api.get<ApiResponse<UserResponse>>('/auth/me')
  },
}
