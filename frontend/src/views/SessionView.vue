<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { sessionsApi } from '@/api'
import type { SessionResponse, ChatMessage } from '@/api/types'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const sessionId = route.params.id as string

const session = ref<SessionResponse | null>(null)
const messages = ref<ChatMessage[]>([])
const userInput = ref('')
const sending = ref(false)
const loading = ref(true)
const chatContainer = ref<HTMLElement | null>(null)

async function fetchSession() {
  try {
    const res = await sessionsApi.get(sessionId)
    session.value = res.data.data
  } catch {
    ElMessage.error('会话不存在')
    router.push('/')
  } finally {
    loading.value = false
  }
}

function scrollToBottom() {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
}

async function sendMessage() {
  const text = userInput.value.trim()
  if (!text || sending.value) return

  // Add user message
  messages.value.push({ role: 'user', content: text })
  userInput.value = ''
  scrollToBottom()

  sending.value = true
  try {
    const res = await sessionsApi.chat(sessionId, { message: text })
    const data = res.data.data

    // Add assistant response
    messages.value.push({ role: 'assistant', content: data.message })

    // Update session image if edited
    if (data.image_url && session.value) {
      session.value.current_image_url = data.image_url
    }
    scrollToBottom()
  } catch {
    messages.value.push({ role: 'assistant', content: '抱歉，处理出错了，请重试。' })
  } finally {
    sending.value = false
  }
}

onMounted(fetchSession)
</script>

<template>
  <div class="session-page">
    <!-- Header -->
    <header class="session-header">
      <el-button text @click="router.push('/')">
        <el-icon><ArrowLeft /></el-icon> 返回
      </el-button>
      <span class="session-title">{{ session?.title || '加载中...' }}</span>
      <el-tag :type="session?.status === 'done' ? 'success' : 'warning'" size="small">
        {{ session?.status === 'done' ? '已完成' : '进行中' }}
      </el-tag>
    </header>

    <!-- Main Content -->
    <div v-if="loading" class="loading-container">
      <el-icon class="is-loading" :size="48"><Loading /></el-icon>
    </div>

    <div v-else class="session-body">
      <!-- Image Preview Panel -->
      <div class="image-panel">
        <div class="image-container">
          <img
            :src="session?.current_image_url || session?.original_image_url"
            alt="编辑图片"
          />
        </div>
        <div class="image-actions">
          <el-button size="small" @click="session && (session.current_image_url = session.original_image_url)">
            查看原图
          </el-button>
        </div>
      </div>

      <!-- Chat Panel -->
      <div class="chat-panel">
        <div class="chat-messages" ref="chatContainer">
          <div v-if="messages.length === 0" class="chat-empty">
            <p>💬 用自然语言描述你想做的编辑</p>
            <div class="suggestions">
              <el-button
                v-for="s in ['去掉背景', '提亮一点', '磨皮美白', '增加对比度']"
                :key="s"
                size="small"
                round
                @click="userInput = s"
              >
                {{ s }}
              </el-button>
            </div>
          </div>

          <div
            v-for="(msg, i) in messages"
            :key="i"
            class="message"
            :class="msg.role"
          >
            <div class="message-avatar">
              {{ msg.role === 'user' ? '👤' : '🎨' }}
            </div>
            <div class="message-content">{{ msg.content }}</div>
          </div>

          <div v-if="sending" class="message assistant">
            <div class="message-avatar">🎨</div>
            <div class="message-content typing">
              <span class="dot"></span>
              <span class="dot"></span>
              <span class="dot"></span>
            </div>
          </div>
        </div>

        <!-- Input Area -->
        <div class="chat-input">
          <el-input
            v-model="userInput"
            placeholder="输入编辑指令，如「去掉背景」「调亮一点」..."
            size="large"
            :disabled="sending"
            @keyup.enter="sendMessage"
          >
            <template #append>
              <el-button
                type="primary"
                :loading="sending"
                @click="sendMessage"
              >
                发送
              </el-button>
            </template>
          </el-input>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.session-page {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg-color);
}

.session-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px 24px;
  background: #fff;
  border-bottom: 1px solid var(--border-color);
}

.session-title {
  font-size: 16px;
  font-weight: 600;
  flex: 1;
}

.loading-container {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #909399;
}

.session-body {
  flex: 1;
  display: flex;
  overflow: hidden;
}

/* Image Panel */
.image-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 16px;
  background: #fff;
  border-right: 1px solid var(--border-color);
}

.image-container {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border-radius: 8px;
  background: #f5f7fa;
}

.image-container img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}

.image-actions {
  padding-top: 12px;
  text-align: center;
}

/* Chat Panel */
.chat-panel {
  width: 400px;
  display: flex;
  flex-direction: column;
  background: #fff;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.chat-empty {
  text-align: center;
  padding: 60px 20px;
  color: #909399;
}

.chat-empty p {
  margin-bottom: 16px;
}

.suggestions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
}

.message {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f0f2f5;
  flex-shrink: 0;
}

.message-content {
  max-width: 80%;
  padding: 10px 14px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.6;
  word-break: break-word;
}

.message.assistant .message-content {
  background: #f0f2f5;
  color: #303133;
}

.message.user .message-content {
  background: #409eff;
  color: #fff;
}

.typing {
  display: flex;
  gap: 4px;
  align-items: center;
}

.dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #c0c4cc;
  animation: typing 1.4s infinite;
}

.dot:nth-child(2) { animation-delay: 0.2s; }
.dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes typing {
  0%, 60%, 100% { opacity: 0.3; transform: scale(0.8); }
  30% { opacity: 1; transform: scale(1); }
}

.chat-input {
  padding: 12px 16px;
  border-top: 1px solid var(--border-color);
}
</style>
