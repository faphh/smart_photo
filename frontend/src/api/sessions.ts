import api from './index'
import type { ApiResponse, SessionResponse, ChatResponse } from './types'

export const sessionsApi = {
  create(data: { image_url: string; title?: string }) {
    return api.post<ApiResponse<SessionResponse>>('/sessions', data)
  },

  list(params?: { page?: number; size?: number }) {
    return api.get<ApiResponse<{ items: SessionResponse[]; total: number }>>('/sessions', { params })
  },

  get(id: string) {
    return api.get<ApiResponse<SessionResponse>>(`/sessions/${id}`)
  },

  delete(id: string) {
    return api.delete<ApiResponse<null>>(`/sessions/${id}`)
  },

  chat(id: string, data: { message: string }) {
    return api.post<ApiResponse<ChatResponse>>(`/sessions/${id}/chat`, data)
  },
}
