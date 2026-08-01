<template>
  <div class="flex h-screen bg-canvas">
    <!-- 侧边栏 -->
    <AppSidebar />

    <!-- 主内容区 -->
    <main class="flex-1 flex flex-col min-w-0">
      <router-view v-slot="{ Component }">
        <transition name="slide" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <!-- 新建笔记浮动按钮 -->
    <button
      @click="createNote"
      class="fixed bottom-8 right-8 w-14 h-14 bg-primary-600 text-white rounded-full shadow-lg
             hover:bg-primary-700 hover:shadow-xl hover:scale-105
             active:scale-95 transition-all duration-200 z-50
             flex items-center justify-center"
      title="新建笔记"
    >
      <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
      </svg>
    </button>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import AppSidebar from './components/AppSidebar.vue'
import { useNotesStore } from './stores/notes'
import { useTheme } from './utils/theme'
import { authApi } from './api/auth'

const router = useRouter()
const store = useNotesStore()
const { initTheme } = useTheme()

onMounted(async () => {
  initTheme()
  // 检查登录状态
  try {
    const status = await authApi.status()
    if (status.enabled && !localStorage.getItem('mk-token')) {
      router.replace('/login')
      return
    }
  } catch (e) { /* 忽略 */ }
  store.fetchCategories()
  store.fetchTags()
  store.fetchRecent()
  store.fetchStats()
})

function createNote() {
  router.push('/notes/new')
}
</script>
