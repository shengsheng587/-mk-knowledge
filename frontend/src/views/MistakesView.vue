<template>
  <div class="page-container">
    <!-- 顶部 -->
    <div class="flex items-center justify-between mb-5">
      <div>
        <h1 class="text-xl font-bold text-surface-900">错题本</h1>
        <p class="text-xs text-surface-400 mt-0.5">共 {{ mistakes.length }} 道错题</p>
      </div>
      <div class="flex items-center gap-2">
        <select v-model="filterSubject" @change="loadMistakes"
          class="text-xs border border-hairline rounded-lg px-2.5 py-1.5 bg-card text-surface-500
                 focus:outline-none focus:ring-1 focus:ring-primary-500/30">
          <option value="">全部学科</option>
          <option v-for="s in subjects" :key="s.name" :value="s.name">{{ s.name }} ({{ s.count }})</option>
        </select>
        <button @click="openCreate" class="btn-primary px-3 py-1.5 text-xs">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/></svg>
          添加错题
        </button>
      </div>
    </div>

    <!-- 错题列表 -->
    <div v-if="mistakes.length === 0" class="text-center py-16 text-surface-300">
      <svg class="w-10 h-10 mx-auto mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"/>
      </svg>
      <p class="text-sm mb-4">还没有错题，添加一道开始记录吧</p>
      <button @click="openCreate" class="btn-primary px-4 py-1.5 text-xs">添加错题</button>
    </div>

    <div v-else class="grid grid-cols-2 gap-3">
      <div v-for="m in mistakes" :key="m.id" class="card p-4 hover:shadow-md transition-shadow group">
        <div class="flex items-start justify-between gap-2 mb-2">
          <h3 class="text-sm font-semibold text-surface-900 leading-snug">{{ m.title }}</h3>
          <div class="flex items-center gap-1 flex-shrink-0 opacity-0 group-hover:opacity-100 transition-opacity">
            <button @click="openEdit(m)" class="p-1 text-surface-300 hover:text-primary-600"><svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/></svg></button>
            <button @click="removeMistake(m)" class="p-1 text-surface-300 hover:text-red-500"><svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg></button>
          </div>
        </div>

        <span class="inline-block px-2 py-0.5 rounded-md text-[10px] font-medium bg-primary-50/60 text-primary-600 mb-2">{{ m.subject || '未分类' }}</span>

        <p v-if="m.question" class="text-xs text-surface-500 line-clamp-2 mb-2 leading-relaxed">{{ m.question }}</p>

        <div class="text-[11px] space-y-1">
          <p class="text-red-400"><span class="text-surface-400">我的答案：</span>{{ m.myAnswer || '—' }}</p>
          <p class="text-emerald-500"><span class="text-surface-400">正确答案：</span>{{ m.correctAnswer || '—' }}</p>
        </div>

        <div v-if="m.reflection" class="mt-2 pt-2 border-t border-hairline">
          <p class="text-[11px] text-surface-400"><span class="text-surface-500">反思：</span>{{ m.reflection }}</p>
        </div>
      </div>
    </div>

    <!-- 新增/编辑弹窗 -->
    <div v-if="showModal" class="fixed inset-0 bg-black/30 flex items-center justify-center z-50" @click.self="closeModal">
      <div class="bg-card rounded-xl shadow-xl p-5 max-w-xl w-full mx-4 max-h-[85vh] flex flex-col">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-sm font-semibold text-surface-900">{{ editingId ? '编辑错题' : '添加错题' }}</h3>
          <button @click="closeModal" class="text-surface-400 hover:text-surface-600"><svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>
        </div>

        <div class="flex-1 overflow-y-auto space-y-3 pr-1">
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-medium text-surface-500 mb-1">标题 *</label>
              <input v-model="form.title" class="input" placeholder="如：三角函数计算错误" />
            </div>
            <div>
              <label class="block text-xs font-medium text-surface-500 mb-1">学科</label>
              <input v-model="form.subject" class="input" placeholder="如：数学" />
            </div>
          </div>
          <div>
            <label class="block text-xs font-medium text-surface-500 mb-1">题干</label>
            <textarea v-model="form.question" class="input textarea min-h-[60px]" placeholder="完整题目"></textarea>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-medium text-surface-500 mb-1">我的错误答案</label>
              <textarea v-model="form.myAnswer" class="input textarea min-h-[60px]" placeholder="当时写错的答案"></textarea>
            </div>
            <div>
              <label class="block text-xs font-medium text-surface-500 mb-1">正确答案</label>
              <textarea v-model="form.correctAnswer" class="input textarea min-h-[60px]" placeholder="正确解答"></textarea>
            </div>
          </div>
          <div>
            <label class="block text-xs font-medium text-surface-500 mb-1">错误原因分析</label>
            <textarea v-model="form.analysis" class="input textarea min-h-[50px]" placeholder="知识点遗忘 / 审题不清 / 计算失误..."></textarea>
          </div>
          <div>
            <label class="block text-xs font-medium text-surface-500 mb-1">反思与改进</label>
            <textarea v-model="form.reflection" class="input textarea min-h-[50px]" placeholder="如何避免再犯？"></textarea>
          </div>
        </div>

        <div class="flex justify-end gap-2 mt-4 pt-3 border-t border-hairline">
          <button @click="closeModal" class="btn-secondary px-4 py-1.5 text-xs">取消</button>
          <button @click="saveMistake" :disabled="!form.title.trim()" class="btn-primary px-4 py-1.5 text-xs">保存</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { mistakesApi } from '../api/learning'

const mistakes = ref([])
const subjects = ref([])
const filterSubject = ref('')
const showModal = ref(false)
const editingId = ref(null)
const form = ref({ title: '', subject: '', question: '', myAnswer: '', correctAnswer: '', analysis: '', reflection: '' })

async function loadMistakes() {
  try {
    const data = await mistakesApi.list(filterSubject.value)
    mistakes.value = data.mistakes || []
  } catch (e) { console.error(e) }
}

async function loadSubjects() {
  try {
    const data = await mistakesApi.subjects()
    subjects.value = data.subjects || []
  } catch (e) { console.error(e) }
}

function openCreate() {
  editingId.value = null
  form.value = { title: '', subject: '', question: '', myAnswer: '', correctAnswer: '', analysis: '', reflection: '' }
  showModal.value = true
}

function openEdit(m) {
  editingId.value = m.id
  form.value = {
    title: m.title, subject: m.subject, question: m.question,
    myAnswer: m.myAnswer, correctAnswer: m.correctAnswer,
    analysis: m.analysis, reflection: m.reflection,
  }
  showModal.value = true
}

function closeModal() { showModal.value = false }

async function saveMistake() {
  const data = {
    title: form.value.title.trim(),
    subject: form.value.subject,
    question: form.value.question,
    my_answer: form.value.myAnswer,
    correct_answer: form.value.correctAnswer,
    analysis: form.value.analysis,
    reflection: form.value.reflection,
  }
  try {
    if (editingId.value) await mistakesApi.update(editingId.value, data)
    else await mistakesApi.create(data)
    closeModal()
    loadMistakes()
    loadSubjects()
  } catch (e) { console.error(e) }
}

async function removeMistake(m) {
  if (!confirm(`删除错题「${m.title}」？`)) return
  await mistakesApi.delete(m.id)
  loadMistakes()
  loadSubjects()
}

onMounted(() => { loadMistakes(); loadSubjects() })
</script>
