<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'

const router = useRouter()
const auth = useAuthStore()

const isRegister = ref(false)
const loading = ref(false)
const form = reactive({
  email: '',
  password: '',
  nickname: '',
})

async function handleSubmit() {
  if (!form.email || !form.password) {
    ElMessage.warning('请填写邮箱和密码')
    return
  }
  loading.value = true
  try {
    if (isRegister.value) {
      await auth.register(form.email, form.password, form.nickname || undefined)
      ElMessage.success('注册成功！')
    } else {
      await auth.login(form.email, form.password)
      ElMessage.success('登录成功！')
    }
    router.push('/')
  } catch {
    // Error already handled by interceptor
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <div class="login-card">
      <div class="login-header">
        <h1>🎨 Smart Photo</h1>
        <p>AI 对话式智能修图平台</p>
      </div>

      <el-form @submit.prevent="handleSubmit" class="login-form">
        <el-form-item v-if="isRegister">
          <el-input
            v-model="form.nickname"
            placeholder="昵称（可选）"
            size="large"
            prefix-icon="User"
          />
        </el-form-item>

        <el-form-item>
          <el-input
            v-model="form.email"
            placeholder="邮箱"
            size="large"
            prefix-icon="Message"
            type="email"
          />
        </el-form-item>

        <el-form-item>
          <el-input
            v-model="form.password"
            placeholder="密码"
            size="large"
            prefix-icon="Lock"
            type="password"
            show-password
          />
        </el-form-item>

        <el-button
          type="primary"
          size="large"
          :loading="loading"
          @click="handleSubmit"
          style="width: 100%"
        >
          {{ isRegister ? '注 册' : '登 录' }}
        </el-button>

        <div class="toggle-mode">
          <span @click="isRegister = !isRegister">
            {{ isRegister ? '已有账号？去登录' : '没有账号？去注册' }}
          </span>
        </div>
      </el-form>
    </div>
  </div>
</template>

<style scoped>
.login-page {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-card {
  width: 420px;
  padding: 40px;
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

.login-header {
  text-align: center;
  margin-bottom: 32px;
}

.login-header h1 {
  font-size: 28px;
  margin-bottom: 8px;
  color: #303133;
}

.login-header p {
  color: #909399;
  font-size: 14px;
}

.login-form {
  margin-top: 20px;
}

.toggle-mode {
  text-align: center;
  margin-top: 16px;
  color: #409eff;
  cursor: pointer;
  font-size: 14px;
}

.toggle-mode:hover {
  text-decoration: underline;
}
</style>
