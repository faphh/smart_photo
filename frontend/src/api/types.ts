/** API response wrapper */
export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T
}

/** Auth types */
export interface RegisterRequest {
  email: string
  password: string
  nickname?: string
}

export interface LoginRequest {
  email: string
  password: string
}

export interface LoginData {
  token: string
  user: UserResponse
}

export interface UserResponse {
  id: string
  email: string
  nickname: string
  plan: string
  credits: number
}

/** Session types */
export interface SessionResponse {
  id: string
  title: string
  original_image_url: string
  current_image_url: string | null
  status: string
  created_at: string
  updated_at: string
}

export interface SessionListResponse {
  items: SessionResponse[]
  total: number
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface ChatResponse {
  session_id: string
  message: string
  status: string
  image_url?: string
}

/** Image types */
export interface ImageUploadResponse {
  url: string
  filename: string
}
