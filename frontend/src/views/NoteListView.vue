<template>
  <div class="page-container">
    <!-- 顶部 -->
    <div class="flex items-center justify-between mb-5">
      <div>
        <h1 class="text-xl font-bold text-surface-900">{{ pageTitle }}</h1>
        <p class="text-xs text-surface-400 mt-0.5">{{ store.notes.length }} 篇笔记</p>
      </div>
      <div class="flex items-center gap-2">
        <router-link to="/notes/new" class="btn-primary px-3 py-1.5 text-xs">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
          </svg>
          新建
        </router-link>
        <select v-model="sortBy" @change="loadNotes"
          class="text-xs border border-hairline rounded-lg px-2.5 py-1.5 bg-card text-surface-500
                 focus:outline-none focus:ring-1 focus:ring-primary-500/30">
          <option value="updated">最近更新</option>
          <option value="created">最早创建</option>
          <option value="title">按标题</option>
        </select>
        <div class="flex bg-surface-100 rounded-lg p-0.5">
          <button @click="viewMode = 'grid'"
            class="p-1.5 rounded-md transition-colors"
            :class="viewMode === 'grid' ? 'bg-card shadow-sm text-primary-600' : 'text-surface-400 hover:text-surface-500'">
            <svg class="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 24 24">
              <path d="M3 3h7v7H3V3zm11 0h7v7h-7V3zM3 14h7v7H3v-7zm11 0h7v7h-7v-7z"/>
            </svg>
          </button>
          <button @click="viewMode = 'list'"
            class="p-1.5 rounded-md transition-colors"
            :class="viewMode === 'list' ? 'bg-card shadow-sm text-primary-600' : 'text-surface-400 hover:text-surface-500'">
            <svg class="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 24 24">
              <path d="M3 4h18v2H3V4zm0 7h18v2H3v-2zm0 7h18v2H3v-2z"/>
            </svg>
          </button>
        </div>
      </div>
    </div>

    <!-- 加载 -->
    <div v-if="store.loading" class="grid grid-cols-3 gap-3">
      <div v-for="i in 6" :key="i" class="card p-4">
        <div class="skeleton h-4 w-3/4 mb-2"></div>
        <div class="skeleton h-3 w-full mb-1"></div>
        <div class="skeleton h-3 w-1/2 mb-3"></div>
        <div class="flex gap-1.5">
          <div class="skeleton h-4 w-10 rounded-full"></div>
          <div class="skeleton h-4 w-14 rounded-full"></div>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-else-if="store.notes.length === 0" class="text-center py-16 text-surface-400">
      <svg class="w-8 h-8 mx-auto mb-3 text-surface-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"/>
      </svg>
      <p class="text-sm text-surface-400 mb-3">还没有笔记</p>
      <router-link to="/notes/new" class="btn-primary px-4 py-1.5 text-xs">新建笔记</router-link>
    </div>

    <!-- 网格视图 -->
    <div v-else-if="viewMode === 'grid'" class="grid grid-cols-3 gap-3">
      <NoteCard v-for="note in store.notes" :key="note.id" :note="note" @click="router.push(`/notes/${note.id}`)" />
    </div>

    <!-- 列表视图 -->
    <div v-else class="card overflow-hidden">
      <router-link v-for="note in store.notes" :key="note.id" :to="`/notes/${note.id}`"
        class="flex items-center gap-3 px-4 py-3 hover:bg-surface-50 transition-colors border-b border-hairline last:border-0 group">
        <svg v-if="note.isPinned" class="w-3 h-3 text-amber-400 flex-shrink-0" fill="currentColor" viewBox="0 0 24 24">
          <path d="M16 12V4h1a1 1 0 000-2H7a1 1 0 000 2h1v8l-2 2.5V14h12v.5L16 12z"/>
        </svg>
        <div class="flex-1 min-w-0">
          <p class="text-xs font-medium text-surface-800 truncate">{{ note.title }}</p>
          <p v-if="note.description" class="text-[11px] text-surface-400 truncate mt-0.5">{{ note.description }}</p>
        </div>
        <div class="flex items-center gap-2 flex-shrink-0">
          <span v-for="tag in note.tags?.slice(0, 2)" :key="tag.id"
            class="tag bg-primary-50/60 text-primary-600 text-[10px]">{{ tag.name }}</span>
          <span class="text-[10px] text-surface-400">{{ timeAgo(note.updatedAt) }}</span>
          <!-- 删除按钮 -->
          <button @click.prevent="confirmDelete(note)"
            class="opacity-0 group-hover:opacity-100 p-1 rounded text-surface-300 hover:text-red-500 transition-all"
            title="删除">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
            </svg>
          </button>
        </div>
      </router-link>
    </div>

    <!-- 删除确认 -->
    <Teleport to="body">
      <div v-if="deleteTarget" @click.self="deleteTarget = null"
        class="fixed inset-0 bg-black/30 flex items-center justify-center z-50">
        <div class="bg-card rounded-xl shadow-xl p-4 max-w-xs mx-4">
          <p class="text-sm text-surface-800 mb-4">删除「{{ deleteTarget?.title }}」？</p>
          <div class="flex justify-end gap-2">
            <button @click="deleteTarget = null" class="btn-secondary px-3 py-1.5 text-xs">取消</button>
            <button @click="doDelete" class="btn-danger px-3 py-1.5 text-xs">删除</button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useNotesStore } from '../stores/notes'
import NoteCard from '../components/NoteCard.vue'

const route = useRoute()
const router = useRouter()
const store = useNotesStore()

const sortBy = ref('updated')
const viewMode = ref('grid')

const pageTitle = computed(() => {
  if (route.query.categoryId) return '分类筛选'
  if (route.query.tag) return `#${route.query.tag}`
  if (route.query.review) return '待复盘'
  return '所有笔记'
})

function loadNotes() {
  store.fetchNotes({ sort: sortBy.value, ...route.query })
}

function timeAgo(dateStr) {
  if (!dateStr) return ''
  const diff = Date.now() - new Date(dateStr).getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 1) return '刚刚'
  if (mins < 60) return `${mins} 分钟前`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours} 小时前`
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

const deleteTarget = ref(null)  // 待删除的笔记

function confirmDelete(note) { deleteTarget.value = note }

async function doDelete() {
  if (!deleteTarget.value) return
  await store.deleteNote(deleteTarget.value.id)
  deleteTarget.value = null
  store.fetchNotes({ sort: sortBy.value, ...route.query })
  store.fetchRecent()
  store.fetchStats()
}

onMounted(loadNotes)
watch(() => route.query, loadNotes)
</script>
