<template>
  <div class="page-container">
    <h1 class="text-xl font-bold text-surface-900 mb-4">搜索</h1>

    <!-- 搜索框 -->
    <div class="relative max-w-xl mb-4">
      <svg class="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-surface-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
      </svg>
      <input ref="searchInput" v-model="query" @keyup.enter="doSearch"
        placeholder="搜索笔记标题、内容..."
        class="w-full pl-10 pr-3 py-2.5 text-sm bg-card border border-hairline rounded-xl text-surface-800 placeholder-surface-400 shadow-sm
               focus:outline-none focus:ring-2 focus:ring-primary-500/20 focus:border-primary-400 transition-all"
      />
      <button v-if="query" @click="query = ''; results = []"
        class="absolute right-3 top-1/2 -translate-y-1/2 text-surface-300 hover:text-surface-500 transition-colors">
        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
        </svg>
      </button>
    </div>

    <div class="flex items-center gap-2 mb-6">
      <button @click="doSearch" class="btn-primary px-3.5 py-1.5 text-xs">
        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
        </svg>
        搜索
      </button>
      <select v-model="filterCategoryId" @change="doSearch"
        class="text-xs border border-hairline rounded-lg px-2.5 py-1.5 bg-card text-surface-500
               focus:outline-none focus:ring-1 focus:ring-primary-500/30">
        <option :value="null">全部分类</option>
        <option v-for="cat in flatCategories" :key="cat.id" :value="cat.id">{{ cat.name }}</option>
      </select>
    </div>

    <!-- 热门标签 -->
    <div v-if="!query && !results.length && !searched" class="mb-6">
      <h2 class="text-[10px] font-semibold text-surface-400 uppercase tracking-widest mb-2.5">热门标签</h2>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="tag in store.tags" :key="tag.id" @click="query = tag.name; doSearch()"
          class="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium
                 bg-surface-50 text-surface-500 hover:bg-primary-50 hover:text-primary-600 transition-all">
          #{{ tag.name }}
        </button>
      </div>
    </div>

    <!-- 搜索结果 -->
    <div v-if="results.length" class="space-y-2">
      <p class="text-xs text-surface-400 mb-3">共 {{ totalResults }} 个结果</p>
      <router-link v-for="r in results" :key="r.id" :to="`/notes/${r.id}`"
        class="card p-4 block">
        <div class="flex items-start gap-2 mb-1.5">
          <span v-if="r.matchType === 'content'"
            class="px-1 py-0.5 text-[10px] rounded bg-amber-50 text-amber-600 font-medium flex-shrink-0 mt-0.5">内容</span>
          <h3 class="text-sm font-medium text-surface-900">{{ r.title }}</h3>
        </div>
        <p v-if="r.snippet" class="text-xs text-surface-500 leading-relaxed mb-2.5 line-clamp-2" v-html="highlight(r.snippet)"></p>
        <div class="flex items-center gap-2 text-[10px] text-surface-400">
          <span v-if="r.categoryName">{{ r.categoryName }}</span>
          <span v-for="t in r.tags" :key="t.name" class="tag bg-primary-50/60 text-primary-600">{{ t.name }}</span>
          <span>{{ timeAgo(r.updatedAt) }}</span>
        </div>
      </router-link>
    </div>

    <!-- 空结果 -->
    <div v-if="searched && !results.length" class="text-center py-12 text-surface-400">
      <svg class="w-8 h-8 mx-auto mb-3 text-surface-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
      </svg>
      <p class="text-sm">没有找到结果</p>
    </div>

    <!-- 初始提示 -->
    <div v-if="!searched && !results.length && !query" class="text-center py-12 text-surface-300">
      <svg class="w-10 h-10 mx-auto mb-3 text-surface-200" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
      </svg>
      <p class="text-sm">输入关键词搜索你的知识库</p>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useNotesStore } from '../stores/notes'

const route = useRoute()
const store = useNotesStore()

const query = ref('')
const results = ref([])
const totalResults = ref(0)
const searched = ref(false)
const filterCategoryId = ref(null)
const searchInput = ref(null)

const flatCategories = computed(() => {
  const flatten = (cats, pfx = '') => {
    let r = []
    for (const c of cats) { r.push({ ...c, name: pfx + c.name }); if (c.children) r.push(...flatten(c.children, pfx + '  ')) }
    return r
  }
  return flatten(store.categories)
})

async function doSearch() {
  if (!query.value.trim()) return
  searched.value = true
  const data = await store.search(query.value.trim())
  results.value = data.results || []
  totalResults.value = data.total || 0
}

function highlight(text) {
  if (!text || !query.value) return text
  const q = query.value.trim()
  const idx = text.toLowerCase().indexOf(q.toLowerCase())
  if (idx === -1) return text
  const before = text.slice(0, idx), match = text.slice(idx, idx + q.length), after = text.slice(idx + q.length)
  return `${before}<mark class="bg-amber-100/70 text-amber-800 rounded px-0.5">${match}</mark>${after}`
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

onMounted(() => {
  if (route.query.q) { query.value = route.query.q; doSearch() }
  else if (route.query.tag) { query.value = route.query.tag; doSearch() }
  store.fetchCategories(); store.fetchTags()
  searchInput.value?.focus()
})
</script>

<style scoped>
.line-clamp-2 { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
</style>
