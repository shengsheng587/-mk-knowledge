<template>
  <div class="card p-4 flex flex-col cursor-pointer group relative" @click="$router.push(`/notes/${note.id}`)">
    <!-- 删除按钮（悬停显示） -->
    <button @click.stop="showConfirm = true"
      class="absolute top-2 right-2 w-6 h-6 flex items-center justify-center rounded-md
             bg-card/80 border border-hairline opacity-0 group-hover:opacity-100
             text-surface-400 hover:text-red-500 hover:border-red-200 hover:bg-red-50
             transition-all duration-150 z-10">
      <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
      </svg>
    </button>

    <!-- 标题 -->
    <div class="flex items-start gap-1.5 mb-2 pr-4">
      <svg v-if="note.isPinned" class="w-3 h-3 text-amber-400 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 24 24">
        <path d="M16 12V4h1a1 1 0 000-2H7a1 1 0 000 2h1v8l-2 2.5V14h12v.5L16 12z"/>
      </svg>
      <h3 class="text-sm font-medium text-surface-900 line-clamp-2 leading-snug">{{ note.title }}</h3>
    </div>

    <p v-if="note.description" class="text-xs text-surface-400 line-clamp-2 mb-3 flex-1 leading-relaxed">{{ note.description }}</p>
    <div v-else class="flex-1"></div>

    <div class="flex items-center justify-between pt-2.5 border-t border-hairline">
      <div class="flex items-center gap-2 min-w-0">
        <span v-if="note.categoryName" class="text-[10px] text-surface-400 truncate max-w-[70px]">{{ note.categoryName }}</span>
        <div class="flex gap-1">
          <span v-for="tag in note.tags?.slice(0, 2)" :key="tag.id"
            class="w-1.5 h-1.5 rounded-full" :style="{ backgroundColor: tag.color || '#6366f1' }" :title="tag.name">
          </span>
          <span v-if="note.tags?.length > 2" class="text-[10px] text-surface-300">+{{ note.tags.length - 2 }}</span>
        </div>
      </div>
      <span class="text-[10px] text-surface-400 flex-shrink-0">{{ timeAgo(note.updatedAt) }}</span>
    </div>

    <!-- 确认删除弹窗 -->
    <Teleport to="body">
      <div v-if="showConfirm" @click.self="showConfirm = false"
        class="fixed inset-0 bg-black/30 flex items-center justify-center z-50">
        <div class="bg-card rounded-xl shadow-xl p-4 max-w-xs mx-4">
          <p class="text-sm text-surface-800 mb-4">删除「{{ note.title }}」？</p>
          <div class="flex justify-end gap-2">
            <button @click="showConfirm = false" class="btn-secondary px-3 py-1.5 text-xs">取消</button>
            <button @click="doDelete" class="btn-danger px-3 py-1.5 text-xs">删除</button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useNotesStore } from '../stores/notes'

const props = defineProps({ note: { type: Object, required: true } })
const router = useRouter()
const store = useNotesStore()
const showConfirm = ref(false)

async function doDelete() {
  await store.deleteNote(props.note.id)
  store.fetchRecent()
  store.fetchStats()
  showConfirm.value = false
}

function timeAgo(dateStr) {
  if (!dateStr) return ''
  const diff = Date.now() - new Date(dateStr).getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 1) return '刚刚'
  if (mins < 60) return `${mins} 分钟前`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours} 小时前`
  if (hours < 720) return `${Math.floor(hours / 24)} 天前`
  return new Date(dateStr).toLocaleDateString('zh-CN')
}
</script>

<style scoped>
.line-clamp-2 { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
</style>
