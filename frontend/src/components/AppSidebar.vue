<template>
  <aside class="w-56 bg-card border-r border-hairline flex flex-col flex-shrink-0 h-screen select-none">
    <!-- Logo -->
    <div class="px-4 py-3.5 border-b border-hairline flex items-center justify-between">
      <div class="flex items-center gap-2">
        <div class="w-7 h-7 bg-gradient-to-br from-primary-500 to-primary-700 rounded-lg flex items-center justify-center flex-shrink-0">
          <svg class="w-3.5 h-3.5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"/>
          </svg>
        </div>
        <div>
          <h1 class="text-sm font-semibold text-surface-900 leading-tight">知识库</h1>
          <p class="text-[10px] text-surface-400 leading-tight">个人知识管理</p>
        </div>
      </div>
      <!-- 主题切换 -->
      <button @click="toggleTheme" class="p-1.5 rounded-lg text-surface-400 hover:text-primary-600 hover:bg-surface-100 transition-colors" :title="isDark ? '切换到亮色' : '切换到暗色'">
        <svg v-if="isDark" class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"/>
        </svg>
        <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"/>
        </svg>
      </button>
    </div>

    <!-- 搜索框 -->
    <div class="px-3 pt-2.5 pb-1.5">
      <div class="relative">
        <svg class="absolute left-2.5 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-surface-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
        </svg>
        <input v-model="searchQuery" @focus="goSearch" @keyup.enter="goSearch"
          placeholder="搜索笔记..."
          class="w-full pl-8 pr-2.5 py-1.5 text-xs bg-surface-50 border border-hairline rounded-lg
                 text-surface-600 placeholder-surface-400
                 focus:outline-none focus:ring-1 focus:ring-primary-500/30 focus:border-primary-400 transition-all"
        />
      </div>
    </div>

    <!-- 导航 + 新建按钮 -->
    <nav class="px-2 py-1 space-y-0.5">
      <!-- 新建笔记 — 放在导航最上方，视觉突出 -->
      <router-link to="/notes/new" class="nav-item bg-primary-50 text-primary-600 font-medium hover:bg-primary-100">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
        </svg>
        新建笔记
      </router-link>

      <div class="my-1.5 border-t border-hairline"></div>

      <router-link to="/" class="nav-item" :class="{ 'nav-item-active': $route.path === '/' }">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/>
        </svg>
        首页
      </router-link>
      <router-link to="/notes" class="nav-item" :class="{ 'nav-item-active': $route.path === '/notes' }">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"/>
        </svg>
        所有笔记
      </router-link>
      <router-link to="/search" class="nav-item" :class="{ 'nav-item-active': $route.path.startsWith('/search') }">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
        </svg>
        搜索
      </router-link>
      <router-link to="/graph" class="nav-item" :class="{ 'nav-item-active': $route.path === '/graph' }">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M8 14v3m4-3v3m4-3v3M3 21h18M3 10h18M3 7l9-4 9 4M4 10h16v11H4V10z"/>
        </svg>
        知识图谱
      </router-link>
      <router-link to="/ai" class="nav-item" :class="{ 'nav-item-active': $route.path === '/ai' }">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
        </svg>
        AI 助手
      </router-link>
      <router-link to="/import" class="nav-item" :class="{ 'nav-item-active': $route.path === '/import' }">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/>
        </svg>
        导入内容
      </router-link>
      <router-link to="/flashcards" class="nav-item" :class="{ 'nav-item-active': $route.path === '/flashcards' }">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/>
        </svg>
        闪卡复习
      </router-link>
      <router-link to="/mistakes" class="nav-item" :class="{ 'nav-item-active': $route.path === '/mistakes' }">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"/>
        </svg>
        错题本
      </router-link>
      <router-link to="/settings" class="nav-item" :class="{ 'nav-item-active': $route.path === '/settings' }">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/>
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
        </svg>
        设置
      </router-link>
    </nav>

    <!-- 分类 -->
    <div class="flex-1 overflow-y-auto px-2 py-1.5">
      <div class="flex items-center justify-between mb-1.5 px-2">
        <span class="text-[10px] font-semibold text-surface-400 uppercase tracking-widest">分类</span>
        <button @click="showAddCategory = true" class="text-surface-300 hover:text-primary-500 transition-colors" title="新建分类">
          <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
          </svg>
        </button>
      </div>

      <div v-if="showAddCategory" class="mb-1.5 flex gap-1 px-2">
        <input v-model="newCategoryName" @keyup.enter="addCategory" @keyup.escape="showAddCategory = false"
          placeholder="名称" ref="categoryInput"
          class="flex-1 px-2 py-1 text-[11px] border border-hairline rounded-md focus:outline-none focus:ring-1 focus:ring-primary-500/30"
        />
        <button @click="addCategory" class="btn-primary px-2 py-1 text-[11px]">+</button>
        <button @click="showAddCategory = false" class="btn-ghost px-1.5 py-1 text-[11px]">×</button>
      </div>

      <div class="space-y-0.5">
        <CategoryTreeItem v-for="cat in store.categories" :key="cat.id" :category="cat" :depth="0" />
      </div>

      <!-- 标签 -->
      <div class="mt-4 pt-3 border-t border-hairline px-1">
        <div class="flex items-center justify-between mb-2 px-1">
          <span class="text-[10px] font-semibold text-surface-400 uppercase tracking-widest">标签</span>
        </div>
        <div class="flex flex-wrap gap-1">
          <router-link v-for="tag in store.tags.slice(0, 20)" :key="tag.id"
            :to="{ path: '/search', query: { tag: tag.name } }"
            class="inline-flex items-center px-2 py-0.5 rounded-md text-[11px] font-medium
                   bg-primary-50/60 text-primary-600 hover:bg-primary-100 transition-colors">
            #{{ tag.name }}
          </router-link>
          <div v-if="store.tags.length === 0" class="text-[11px] text-surface-400 px-1">暂无标签</div>
        </div>
      </div>
    </div>

    <!-- 底部 -->
    <div class="px-4 py-2.5 border-t border-hairline">
      <div class="flex items-center justify-between text-[11px] text-surface-400">
        <span>{{ store.stats?.totalNotes || 0 }} 篇</span>
        <span>{{ store.stats?.totalWords || 0 }} 字</span>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useNotesStore } from '../stores/notes'
import { useTheme } from '../utils/theme'
import CategoryTreeItem from './CategoryTreeItem.vue'

const router = useRouter()
const store = useNotesStore()
const { isDark, toggleTheme } = useTheme()

const searchQuery = ref('')
const showAddCategory = ref(false)
const newCategoryName = ref('')

function goSearch() {
  if (searchQuery.value.trim()) {
    router.push({ path: '/search', query: { q: searchQuery.value.trim() } })
    searchQuery.value = ''
  }
}

async function addCategory() {
  if (!newCategoryName.value.trim()) return
  await store.createCategory({ name: newCategoryName.value.trim() })
  newCategoryName.value = ''
  showAddCategory.value = false
}
</script>

<style scoped>
.nav-item {
  @apply flex items-center gap-2 px-2.5 py-1.5 text-xs text-surface-500 rounded-lg
         transition-all duration-150 hover:bg-surface-50 hover:text-surface-700;
}
.nav-item-active {
  @apply bg-primary-50/60 text-primary-600 font-medium;
}
</style>
