<template>
  <div class="page-container">
    <!-- 头部 -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h1 class="text-xl font-bold text-surface-900">首页</h1>
        <p class="text-sm text-surface-400 mt-0.5">知识库概览</p>
      </div>
      <router-link to="/notes/new" class="btn-primary px-3.5 py-1.5 text-xs">
        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
        </svg>
        新建笔记
      </router-link>
    </div>

    <!-- 统计横条 -->
    <div class="grid grid-cols-4 gap-3 mb-6">
      <div v-for="s in statItems" :key="s.label"
        class="card px-4 py-3 flex items-center gap-3 cursor-default">
        <div class="flex flex-col">
          <span class="text-lg font-semibold text-surface-900 leading-tight">{{ s.value }}</span>
          <span class="text-[11px] text-surface-400 leading-tight mt-0.5">{{ s.label }}</span>
        </div>
      </div>
    </div>

    <!-- 待复盘 -->
    <div v-if="reviewNotes.length" class="card p-4 mb-4">
      <div class="flex items-center justify-between mb-3">
        <h2 class="text-xs font-semibold text-surface-500 uppercase tracking-wider">待复盘</h2>
        <router-link :to="{ path: '/notes', query: { review: 1 } }" class="text-[11px] text-primary-500 hover:text-primary-600">全部 →</router-link>
      </div>
      <div class="flex flex-wrap gap-2">
        <router-link v-for="n in reviewNotes" :key="n.id" :to="`/notes/${n.id}`"
          class="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs bg-emerald-50 text-emerald-700 hover:bg-emerald-100 transition-colors">
          <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/></svg>
          {{ n.title }}
          <span v-if="n.reviewDate" class="text-[10px] opacity-70">{{ n.reviewDate }}</span>
        </router-link>
      </div>
    </div>

    <div class="grid grid-cols-2 gap-4">
      <!-- 最近更新 -->
      <div class="card p-4">
        <div class="flex items-center justify-between mb-3">
          <h2 class="text-xs font-semibold text-surface-500 uppercase tracking-wider">最近更新</h2>
          <router-link to="/notes" class="text-[11px] text-primary-500 hover:text-primary-600">全部 →</router-link>
        </div>
        <div v-if="store.recentNotes.length" class="space-y-0.5">
          <router-link v-for="note in store.recentNotes" :key="note.id"
            :to="`/notes/${note.id}`"
            class="flex items-center justify-between px-2.5 py-2 rounded-lg hover:bg-surface-50 transition-colors gap-3">
            <div class="min-w-0 flex-1">
              <p class="text-sm font-medium text-surface-800 truncate">{{ note.title }}</p>
              <p v-if="note.description" class="text-[11px] text-surface-400 truncate mt-0.5">{{ note.description }}</p>
            </div>
            <span class="text-[11px] text-surface-400 flex-shrink-0">{{ timeAgo(note.updatedAt) }}</span>
          </router-link>
        </div>
        <div v-else class="text-center py-6 text-surface-400 text-xs">还没有笔记</div>
      </div>

      <!-- 置顶 -->
      <div class="card p-4">
        <div class="flex items-center justify-between mb-3">
          <h2 class="text-xs font-semibold text-surface-500 uppercase tracking-wider">置顶</h2>
          <svg class="w-3 h-3 text-amber-400" fill="currentColor" viewBox="0 0 24 24">
            <path d="M16 12V4h1a1 1 0 000-2H7a1 1 0 000 2h1v8l-2 2.5V14h12v.5L16 12z"/>
          </svg>
        </div>
        <div v-if="store.pinnedNotes.length" class="space-y-0.5">
          <router-link v-for="note in store.pinnedNotes" :key="note.id"
            :to="`/notes/${note.id}`"
            class="flex items-center justify-between px-2.5 py-2 rounded-lg hover:bg-surface-50 transition-colors">
            <div class="min-w-0 flex-1">
              <p class="text-sm font-medium text-surface-800 truncate">{{ note.title }}</p>
              <p class="text-[11px] text-surface-400 truncate mt-0.5">{{ note.categoryName || '未分类' }}</p>
            </div>
          </router-link>
        </div>
        <div v-else class="text-center py-6 text-surface-400 text-xs">暂无置顶笔记</div>
      </div>
    </div>

    <!-- 分类分布 -->
    <div v-if="categoryStats.length" class="card p-4 mt-4">
      <h2 class="text-xs font-semibold text-surface-500 uppercase tracking-wider mb-3">分类分布</h2>
      <div class="flex flex-wrap gap-1.5">
        <router-link v-for="cs in categoryStats" :key="cs.name"
          :to="{ path: '/notes', query: { categoryId: findCategoryId(cs.name) } }"
          class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs bg-surface-50 text-surface-600 hover:bg-surface-100 transition-colors"
        >
          <span class="w-1.5 h-1.5 rounded-full bg-primary-400"></span>
          {{ cs.name }}
          <span class="text-[10px] text-surface-400">{{ cs.count }}</span>
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useNotesStore } from '../stores/notes'
import { notesApi } from '../api/notes'

const router = useRouter()
const store = useNotesStore()
const reviewNotes = ref([])

const statItems = computed(() => [
  { label: '笔记', value: store.stats?.totalNotes || 0 },
  { label: '分类', value: store.stats?.totalCategories || 0 },
  { label: '标签', value: store.stats?.totalTags || 0 },
  { label: '字数', value: store.stats?.totalWords || 0 },
])

const categoryStats = computed(() => store.stats?.categoryStats || [])

function timeAgo(dateStr) {
  if (!dateStr) return ''
  const diff = Date.now() - new Date(dateStr).getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 1) return '刚刚'
  if (mins < 60) return `${mins} 分钟前`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours} 小时前`
  const days = Math.floor(hours / 24)
  if (days < 30) return `${days} 天前`
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

function findCategoryId(name) {
  const find = (cats) => {
    for (const c of cats) {
      if (c.name === name) return c.id
      if (c.children) { const r = find(c.children); if (r) return r }
    }
    return null
  }
  return find(store.categories)
}

onMounted(() => {
  store.fetchStats()
  store.fetchPinned()
  loadReviewNotes()
})

async function loadReviewNotes() {
  try {
    const data = await notesApi.list({ review: 1, sort: 'updated' })
    reviewNotes.value = (data.notes || []).slice(0, 8)
  } catch (e) { console.error(e) }
}
</script>
