<template>
  <div class="min-h-screen flex items-center justify-center bg-canvas">
    <div class="card p-8 w-full max-w-sm mx-4">
      <!-- Logo -->
      <div class="flex flex-col items-center mb-6">
        <div class="w-12 h-12 bg-gradient-to-br from-primary-500 to-primary-700 rounded-2xl flex items-center justify-center mb-3">
          <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"/>
          </svg>
        </div>
        <h1 class="text-lg font-bold text-surface-900">MK · 知识库</h1>
        <p class="text-xs text-surface-400 mt-1">请输入访问密码</p>
      </div>

      <form @submit.prevent="doLogin">
        <input v-model="password" type="password" placeholder="访问密码" autofocus
          class="input text-center mb-3" />
        <p v-if="error" class="text-xs text-red-500 text-center mb-3">{{ error }}</p>
        <button type="submit" :disabled="logging || !password" class="btn-primary w-full py-2">
          <svg v-if="logging" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
          {{ logging ? '登录中...' : '进入知识库' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { authApi } from '../api/auth'

const router = useRouter()
const password = ref('')
const logging = ref(false)
const error = ref('')

async function doLogin() {
  logging.value = true
  error.value = ''
  try {
    const result = await authApi.login(password.value)
    localStorage.setItem('mk-token', result.token)
    router.push('/')
  } catch (e) {
    error.value = e.message
  } finally { logging.value = false }
}
</script>
