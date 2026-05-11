<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { sessionsApi, imagesApi } from '@/api'
import type { SessionResponse } from '@/api/types'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const auth = useAuthStore()
const sessions = ref<SessionResponse[]>([])
const loading = ref(false)
const uploading = ref(false)

async function fetchSessions() {
  loading.value = true
  try {
    const res = await sessionsApi.list()
    sessions.value = res.data.data.items
  } catch {
    // handled by interceptor
  } finally {
    loading.value = false
  }
}

async function handleUpload(file: File) {
  uploading.value = true
  try {
    // 1. Upload image
    const uploadRes = await imagesApi.upload(file)
    const imageUrl = uploadRes.data.data.url

    // 2. Create session
    const sessionRes = await sessionsApi.create({
      image_url: imageUrl,
      title: file.name,
    })
    const sessionId = sessionRes.data.data.id

    ElMessage.success('图片上传成功！')
    router.push(`/session/${sessionId}`)
  } catch {
    // handled by interceptor
  } finally {
    uploading.value = false
  }
}

function onFileChange(uploadFile: { raw: File }) {
  handleUpload(uploadFile.raw)
}

async function deleteSession(id: string) {
  try {
    await ElMessageBox.confirm('确定删除这个编辑会话？', '提示', { type: 'warning' })
    await sessionsApi.delete(id)
    ElMessage.success('已删除')
    fetchSessions()
  } catch {
    // cancelled
  }
}

function goToSession(id: string) {
  router.push(`/session/${id}`)
}

onMounted(() => {
  auth.fetchUser()
  fetchSessions()
})
</script>

<template>
  <div class="home-page">
    <!-- Header -->
    <header class="app-header">
      <div class="logo">🎨 Smart Photo</div>
      <div class="header-right">
        <span class="user-info">
          {{ auth.user?.nickname || auth.user?.email }}
          <el-tag size="small" type="info">{{ auth.user?.plan || 'free' }}</el-tag>
          <el-tag size="small">{{ auth.user?.credits ?? 0 }} 积分</el-tag>
        </span>
        <el-button text @click="auth.logout(); router.push('/login')">退出</el-button>
      </div>
    </header>

    <!-- Main Content -->
    <main class="main-content">
      <!-- Upload Area -->
      <div class="upload-section">
        <el-upload
          drag
          :auto-upload="false"
          :show-file-list="false"
          :on-change="onFileChange"
          accept="image/*"
          :disabled="uploading"
        >
          <div v-if="uploading" class="upload-loading">
            <el-icon :size="48" class="is-loading"><Loading /></el-icon>
            <p>正在上传...</p>
          </div>
          <div v-else>
            <el-icon :size="64"><UploadFilled /></el-icon>
            <p>拖拽或点击上传图片开始编辑</p>
            <p class="upload-hint">支持 JPG / PNG / WebP，最大 20MB</p>
          </div>
        </el-upload>
      </div>

      <!-- Sessions List -->
      <div class="sessions-section">
        <h2>编辑历史</h2>
        <div v-if="loading" class="loading-state">
          <el-icon class="is-loading" :size="32"><Loading /></el-icon>
        </div>
        <div v-else-if="sessions.length === 0" class="empty-state">
          <el-empty description="暂无编辑记录，上传图片开始创作吧！" />
        </div>
        <div v-else class="sessions-grid">
          <div
            v-for="s in sessions"
            :key="s.id"
            class="session-card"
            @click="goToSession(s.id)"
          >
            <div class="session-image">
              <img
                :src="s.current_image_url || s.original_image_url"
                :alt="s.title"
                loading="lazy"
              />
            </div>
            <div class="session-info">
              <span class="session-title">{{ s.title || '未命名' }}</span>
              <el-tag :type="s.status === 'done' ? 'success' : 'warning'" size="small">
                {{ s.status === 'done' ? '已完成' : '进行中' }}
              </el-tag>
            </div>
            <el-button
              class="delete-btn"
              type="danger"
              :icon="'Delete'"
              size="small"
              circle
              @click.stop="deleteSession(s.id)"
            />
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<style scoped>
.home-page {
  min-height: 100vh;
  background: var(--bg-color);
}

.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 32px;
  background: #fff;
  border-bottom: 1px solid var(--border-color);
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.logo {
  font-size: 22px;
  font-weight: bold;
  color: #303133;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #606266;
}

.main-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 32px 24px;
}

.upload-section {
  margin-bottom: 40px;
}

.upload-section :deep(.el-upload-dragger) {
  padding: 48px 24px;
  border-radius: 12px;
}

.upload-hint {
  color: #909399;
  font-size: 12px;
  margin-top: 8px;
}

.upload-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  color: #409eff;
}

.sessions-section h2 {
  margin-bottom: 20px;
  font-size: 20px;
  color: #303133;
}

.sessions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 16px;
}

.session-card {
  position: relative;
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  transition: transform 0.2s, box-shadow 0.2s;
}

.session-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.session-image {
  width: 100%;
  height: 180px;
  overflow: hidden;
  background: #f5f7fa;
}

.session-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.session-info {
  padding: 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.session-title {
  font-size: 14px;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
  margin-right: 8px;
}

.delete-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  opacity: 0;
  transition: opacity 0.2s;
}

.session-card:hover .delete-btn {
  opacity: 1;
}

.loading-state {
  text-align: center;
  padding: 40px;
  color: #909399;
}

.empty-state {
  padding: 60px 0;
}
</style>
