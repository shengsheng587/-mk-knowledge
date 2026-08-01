<template>
  <div class="flex-1 flex h-full">
    <div class="flex-1 flex flex-col min-w-0">
      <!-- 工具栏 -->
      <div class="flex items-center justify-between px-5 py-2.5 border-b border-hairline bg-card">
        <div class="flex items-center gap-2">
          <button @click="goBack" class="btn-ghost px-2 py-1.5 rounded-lg">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"/>
            </svg>
          </button>
          <span class="w-px h-4 bg-surface-200"></span>
          <span class="text-xs text-surface-400">{{ isEdit ? '编辑笔记' : '新建笔记' }}</span>
        </div>
        <div class="flex items-center gap-2">
          <!-- 模板选择（仅新建时） -->
          <select v-if="!isEdit" v-model="selectedTemplate" @change="applyTemplate"
            class="text-xs border border-hairline rounded-lg px-2.5 py-1.5 bg-card text-surface-500
                   focus:outline-none focus:ring-1 focus:ring-primary-500/30">
            <option value="">📋 选择模板</option>
            <option v-for="t in templates" :key="t.name" :value="t.name">{{ t.name }}</option>
          </select>
          <select v-model="form.categoryId"
            class="text-xs border border-hairline rounded-lg px-2.5 py-1.5 bg-card text-surface-500
                   focus:outline-none focus:ring-1 focus:ring-primary-500/30">
            <option :value="null">未分类</option>
            <option v-for="cat in flatCategories" :key="cat.id" :value="cat.id">{{ cat.name }}</option>
          </select>
          <button @click="saveNote" :disabled="saving" class="btn-primary px-3.5 py-1.5 text-xs">
            <svg v-if="saving" class="w-3.5 h-3.5 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/>
            </svg>
            <svg v-else class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/>
            </svg>
            {{ saving ? '保存中' : '保存' }}
          </button>
        </div>
      </div>

      <!-- 错误提示 -->
      <div v-if="saveError" class="px-5 py-2 bg-red-50 border-b border-red-100">
        <p class="text-xs text-red-600 flex items-center gap-1.5">
          <svg class="w-3.5 h-3.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
          </svg>
          {{ saveError }}
        </p>
      </div>

      <!-- 标题 -->
      <div class="px-5 pt-3.5 pb-1.5 bg-card">
        <input v-model="form.title" placeholder="输入标题..."
          class="w-full text-lg font-semibold text-surface-900 placeholder-surface-300 border-none outline-none bg-transparent"
        />
      </div>

      <!-- 标签 + 来源 -->
      <div class="px-5 pb-2.5 bg-card">
        <div class="flex items-center gap-1.5 flex-wrap">
          <span v-for="(tag, i) in tagList" :key="i"
            class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[11px] font-medium bg-primary-50/60 text-primary-600">
            #{{ tag }}
            <button @click="removeTag(i)" class="hover:text-primary-800"><svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>
          </span>
          <input v-model="tagInput" @keyup.enter="addTag" @keyup.backspace="removeLastTag"
            placeholder="添加标签..." class="text-xs text-surface-400 placeholder-surface-300 border-none outline-none bg-transparent min-w-[70px]"
          />
        </div>
        <!-- 来源登记 -->
        <div class="flex items-center gap-1.5 mt-2">
          <svg class="w-3.5 h-3.5 text-surface-300 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.828 10.172a4 4 0 010 5.656l-4 4a4 4 0 01-5.656-5.656l2.172-2.172m10.828-5.656a4 4 0 00-5.656-5.656l-4 4a4 4 0 005.656 5.656l2.172-2.172"/>
          </svg>
          <select v-model="form.sourceType" class="text-[11px] border border-hairline rounded-md px-1.5 py-1 bg-card text-surface-500 focus:outline-none">
            <option value="">来源类型</option>
            <option value="book">📖 书籍</option>
            <option value="course">🎓 网课</option>
            <option value="link">🔗 网页/文献</option>
            <option value="other">📝 其他</option>
          </select>
          <input v-model="form.source" placeholder="资料来源（书名 / 链接 / 网课）..."
            class="flex-1 text-[11px] text-surface-500 placeholder-surface-300 border-none outline-none bg-transparent" />
        </div>
      </div>

      <!-- 编辑 + 预览 -->
      <div class="flex-1 flex bg-card min-h-0">
        <div class="flex-1 flex flex-col border-r border-hairline">
          <div class="px-5 py-1.5 bg-surface-50 border-b border-hairline flex items-center justify-between">
            <span class="text-[10px] font-medium text-surface-400 uppercase tracking-wider">编辑</span>
            <div class="flex items-center gap-0.5">
              <!-- 插入图片 -->
              <button @click="fileInputRef.click()" class="p-1 rounded text-surface-400 hover:text-primary-600 hover:bg-card transition-colors" title="插入图片">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/>
                </svg>
              </button>
              <!-- 上传附件 -->
              <button @click="attachInputRef.click()" class="p-1 rounded text-surface-400 hover:text-primary-600 hover:bg-card transition-colors" title="上传附件">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.586a4 4 0 00-5.656-5.656l-6.415 6.585a6 6 0 108.486 8.486L20.5 13"/>
                </svg>
              </button>
              <input ref="fileInputRef" type="file" accept="image/*" class="hidden" @change="insertImage" />
              <input ref="attachInputRef" type="file" class="hidden" @change="uploadAttachment" />
            </div>
          </div>
          <textarea ref="contentTextarea" v-model="form.content" @input="onContentChange"
            placeholder="开始写点什么..."
            class="flex-1 w-full px-5 py-3 text-sm leading-relaxed text-surface-800 border-none outline-none resize-none bg-card font-mono"
          ></textarea>
        </div>
        <div class="flex-1 flex flex-col overflow-hidden">
          <div class="px-5 py-1.5 bg-surface-50 border-b border-hairline">
            <span class="text-[10px] font-medium text-surface-400 uppercase tracking-wider">预览</span>
          </div>
          <div class="flex-1 overflow-y-auto px-5 py-3">
            <div v-if="form.content" class="markdown-body" v-html="renderedContent"></div>
            <div v-else class="flex items-center justify-center h-full text-surface-300 text-xs">输入内容后显示预览</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useNotesStore } from '../stores/notes'
import { uploadApi } from '../api/upload'
import { templatesApi } from '../api/learning'
import { renderMarkdown } from '../utils/markdown'

const router = useRouter()
const route = useRoute()
const store = useNotesStore()

const isEdit = computed(() => !!route.params.id)
const saving = ref(false)
const tagInput = ref('')
const tagList = ref([])
const form = ref({ title: '', content: '', categoryId: null, source: '', sourceType: '' })

// 模板
const templates = ref([])
const selectedTemplate = ref('')

async function loadTemplates() {
  try {
    const data = await templatesApi.list()
    templates.value = data.templates || []
  } catch (e) { console.error(e) }
}

function applyTemplate() {
  const t = templates.value.find(x => x.name === selectedTemplate.value)
  if (!t) return
  form.value.content = t.content
  form.value.title = ''
}

// 上传相关
const fileInputRef = ref(null)
const attachInputRef = ref(null)
const contentTextarea = ref(null)

function insertAtCursor(text) {
  const ta = contentTextarea.value
  if (!ta) { form.value.content += text; return }
  const start = ta.selectionStart ?? form.value.content.length
  const end = ta.selectionEnd ?? start
  form.value.content = form.value.content.slice(0, start) + text + form.value.content.slice(end)
  // 光标定位到插入内容之后
  requestAnimationFrame(() => {
    ta.focus()
    const pos = start + text.length
    ta.setSelectionRange(pos, pos)
  })
}

async function insertImage(e) {
  const file = e.target.files?.[0]
  e.target.value = ''
  if (!file) return
  try {
    const result = await uploadApi.upload(file)
    if (result.isImage) {
      insertAtCursor(`\n![${file.name}](${result.url})\n`)
    } else {
      insertAtCursor(`\n[附件: ${file.name}](${result.url})\n`)
    }
  } catch (err) {
    saveError.value = `图片上传失败: ${err.message}`
  }
}

async function uploadAttachment(e) {
  const file = e.target.files?.[0]
  e.target.value = ''
  if (!file) return
  try {
    const result = await uploadApi.upload(file)
    insertAtCursor(`\n[📎 ${file.name}](${result.url})\n`)
  } catch (err) {
    saveError.value = `附件上传失败: ${err.message}`
  }
}

const renderedContent = computed(() => renderMarkdown(form.value.content))

const flatCategories = computed(() => {
  const flatten = (cats, pfx = '') => { let r = []; for (const c of cats) { r.push({ ...c, name: pfx + c.name }); if (c.children) r.push(...flatten(c.children, pfx + '  ')) } return r }
  return flatten(store.categories)
})

function addTag() { const t = tagInput.value.trim(); if (t && !tagList.value.includes(t)) tagList.value.push(t); tagInput.value = '' }
function removeTag(i) { tagList.value.splice(i, 1) }
function removeLastTag() { if (!tagInput.value && tagList.value.length) tagList.value.pop() }
function onContentChange() {
  const matches = form.value.content.match(/#([\w一-鿿-]+)/g)
  if (matches) tagList.value = [...new Set([...tagList.value, ...matches.map(m => m.slice(1))])]
}

const saveError = ref('')

async function saveNote() {
  if (!form.value.title.trim()) form.value.title = '无标题'
  saving.value = true
  saveError.value = ''
  try {
    const data = new FormData()
    data.append('title', form.value.title)
    data.append('content', form.value.content)
    // 重要：categoryId 为 null 时不传该字段，避免后端解析 int 失败
    if (form.value.categoryId != null) {
      data.append('categoryId', String(form.value.categoryId))
    }
    data.append('tags', tagList.value.join(','))
    if (form.value.source) data.append('source', form.value.source)
    if (form.value.sourceType) data.append('source_type', form.value.sourceType)
    if (isEdit.value) {
      await store.updateNote(route.params.id, data)
      // 编辑完成 → 回到阅读页查看效果
      router.push(`/notes/${route.params.id}`)
    } else {
      const r = await store.createNote(data)
      // 新建完成 → 跳到编辑页继续写
      router.replace(`/notes/${r.id}/edit`)
    }
    store.fetchRecent(); store.fetchStats()
  } catch (e) {
    saveError.value = e.message || '保存失败，请重试'
    console.error('保存笔记失败:', e)
  } finally { saving.value = false }
}

function goBack() { isEdit.value ? router.push(`/notes/${route.params.id}`) : router.push('/notes') }

onMounted(async () => {
  if (isEdit.value) {
    const n = await store.fetchNote(route.params.id)
    if (n) { form.value.title = n.title; form.value.content = n.content; form.value.categoryId = n.categoryId; form.value.source = n.source || ''; form.value.sourceType = n.sourceType || ''; tagList.value = (n.tags || []).map(t => t.name) }
  } else {
    loadTemplates()
  }
  store.fetchCategories()
})
</script>
