<template>
  <div class="group relative">
    <router-link :to="categoryLink" class="cat-item" :class="{ 'cat-item-active': isActive }"
      :style="{ paddingLeft: `${8 + depth * 14}px` }">
      <svg class="w-3 h-3 flex-shrink-0 text-surface-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path v-if="hasChildren && !isExpanded" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/>
        <path v-else-if="hasChildren && isExpanded" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/>
        <path v-else stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z"/>
      </svg>
      <span class="truncate flex-1 text-xs">{{ category.name }}</span>
      <span v-if="category.noteCount" class="text-[10px] text-surface-400 bg-surface-50 px-1 rounded-sm">{{ category.noteCount }}</span>
      <!-- 删除分类 -->
      <button v-if="!hasChildren" @click.prevent.stop="showConfirm = true"
        class="opacity-0 group-hover:opacity-100 p-0.5 rounded text-surface-300 hover:text-red-500 transition-all">
        <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
        </svg>
      </button>
    </router-link>
    <div v-if="hasChildren && isExpanded">
      <CategoryTreeItem v-for="child in category.children" :key="child.id" :category="child" :depth="depth + 1" />
    </div>

    <!-- 确认删除 -->
    <Teleport to="body">
      <div v-if="showConfirm" @click.self="showConfirm = false"
        class="fixed inset-0 bg-black/30 flex items-center justify-center z-50">
        <div class="bg-card rounded-xl shadow-xl p-4 max-w-xs mx-4">
          <p class="text-sm text-surface-800 mb-4">删除分类「{{ category.name }}」？<br/><span class="text-[11px] text-surface-400">分类下的笔记不会被删除</span></p>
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
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useNotesStore } from '../stores/notes'

const props = defineProps({
  category: { type: Object, required: true },
  depth: { type: Number, default: 0 },
})

const route = useRoute()
const store = useNotesStore()
const isExpanded = ref(props.depth < 1)
const showConfirm = ref(false)

const hasChildren = computed(() => props.category.children?.length > 0)
const isActive = computed(() => route.query.categoryId === String(props.category.id))
const categoryLink = computed(() => ({ path: '/notes', query: { categoryId: props.category.id } }))

async function doDelete() {
  await store.deleteCategory(props.category.id)
  showConfirm.value = false
}
</script>

<style scoped>
.cat-item {
  @apply flex items-center gap-1.5 py-1 text-xs text-surface-500 rounded-md
         transition-all duration-150 cursor-pointer hover:bg-surface-50 hover:text-surface-700;
}
.cat-item-active {
  @apply bg-primary-50/50 text-primary-600 font-medium;
}
</style>
