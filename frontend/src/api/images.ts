import api from './index'
import type { ApiResponse, ImageUploadResponse } from './types'

export const imagesApi = {
  upload(file: File) {
    const formData = new FormData()
    formData.append('file', file)
    return api.post<ApiResponse<ImageUploadResponse>>('/images/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 60000,
    })
  },
}
