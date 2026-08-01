import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { notesApi } from '../api/notes'
import { categoriesApi } from '../api/categories'
import { searchApi } from '../api/search'
import { statsApi } from '../api/stats'

export const useNotesStore = defineStore('notes', () => {
  // 状态
  const notes = ref([])
  const currentNote = ref(null)
  const categories = ref([])
  const tags = ref([])
  const recentNotes = ref([])
  const pinnedNotes = ref([])
  const stats = ref(null)
  const loading = ref(false)
  const searchResults = ref([])

  // 计算属性
  const noteCount = computed(() => notes.value.length)
  const recentCount = computed(() => recentNotes.value.length)

  // 获取所有笔记
  async function fetchNotes(params = {}) {
    loading.value = true
    try {
      const data = await notesApi.list(params)
      notes.value = data.notes || []
    } finally {
      loading.value = false
    }
  }

  // 获取单篇笔记
  async function fetchNote(id) {
    loading.value = true
    try {
      const data = await notesApi.get(id)
      currentNote.value = data
      return data
    } finally {
      loading.value = false
    }
  }

  // 创建笔记
  async function createNote(formData) {
    const data = await notesApi.create(formData)
    notes.value.unshift(data)
    return data
  }

  // 更新笔记
  async function updateNote(id, formData) {
    const data = await notesApi.update(id, formData)
    const idx = notes.value.findIndex(n => n.id === id)
    if (idx !== -1) notes.value[idx] = { ...notes.value[idx], ...data }
    if (currentNote.value?.id === id) currentNote.value = { ...currentNote.value, ...data }
    return data
  }

  // 删除笔记
  async function deleteNote(id) {
    await notesApi.delete(id)
    notes.value = notes.value.filter(n => n.id !== id)
    if (currentNote.value?.id === id) currentNote.value = null
  }

  // 切换置顶
  async function togglePin(id) {
    const data = await notesApi.togglePin(id)
    const idx = notes.value.findIndex(n => n.id === id)
    if (idx !== -1) notes.value[idx].isPinned = data.isPinned
    if (currentNote.value?.id === id) currentNote.value.isPinned = data.isPinned
  }

  // 获取分类
  async function fetchCategories() {
    try {
      const data = await categoriesApi.list()
      categories.value = data.categories || []
    } catch (e) {
      console.error('获取分类失败:', e)
    }
  }

  // 创建分类
  async function createCategory(data) {
    const result = await categoriesApi.create(data)
    await fetchCategories()
    return result
  }

  // 删除分类
  async function deleteCategory(id) {
    await categoriesApi.delete(id)
    await fetchCategories()
  }

  // 获取标签
  async function fetchTags() {
    try {
      const data = await searchApi.tags()
      tags.value = data.tags || []
    } catch (e) {
      console.error('获取标签失败:', e)
    }
  }

  // 获取最近笔记
  async function fetchRecent() {
    try {
      const data = await notesApi.getRecent(5)
      recentNotes.value = data.notes || []
    } catch (e) {
      console.error('获取最近笔记失败:', e)
    }
  }

  // 获取置顶笔记
  async function fetchPinned() {
    try {
      const data = await notesApi.getPinned()
      pinnedNotes.value = data.notes || []
    } catch (e) {
      console.error('获取置顶笔记失败:', e)
    }
  }

  // 搜索
  async function search(query) {
    loading.value = true
    try {
      const data = await searchApi.search({ q: query })
      searchResults.value = data.results || []
      return data
    } finally {
      loading.value = false
    }
  }

  // 获取统计
  async function fetchStats() {
    try {
      const data = await statsApi.get()
      stats.value = data
    } catch (e) {
      console.error('获取统计失败:', e)
    }
  }

  // 清空当前笔记
  function clearCurrentNote() {
    currentNote.value = null
  }

  return {
    notes, currentNote, categories, tags,
    recentNotes, pinnedNotes, stats,
    loading, searchResults,
    noteCount, recentCount,
    fetchNotes, fetchNote, createNote, updateNote, deleteNote,
    togglePin, fetchCategories, createCategory, deleteCategory,
    fetchTags, fetchRecent, fetchPinned,
    search, fetchStats, clearCurrentNote,
  }
})
