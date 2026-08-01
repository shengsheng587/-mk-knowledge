<template>
  <div class="page-container max-w-3xl">
    <h1 class="text-xl font-bold text-surface-900 mb-1">导入内容</h1>
    <p class="text-xs text-surface-400 mb-6">网页剪藏 · PDF 导入 · 图片 OCR</p>

    <!-- Tab 切换 -->
    <div class="flex gap-1 bg-surface-100 rounded-xl p-1 mb-5 w-fit">
      <button @click="tab = 'clip'" class="px-4 py-1.5 rounded-lg text-xs font-medium transition-colors"
        :class="tab === 'clip' ? 'bg-card shadow-sm text-primary-600' : 'text-surface-500 hover:text-surface-700'">
        网页剪藏
      </button>
      <button @click="tab = 'pdf'" class="px-4 py-1.5 rounded-lg text-xs font-medium transition-colors"
        :class="tab === 'pdf' ? 'bg-card shadow-sm text-primary-600' : 'text-surface-500 hover:text-surface-700'">
        PDF 导入
      </button>
      <button @click="tab = 'ocr'" class="px-4 py-1.5 rounded-lg text-xs font-medium transition-colors"
        :class="tab === 'ocr' ? 'bg-card shadow-sm text-primary-600' : 'text-surface-500 hover:text-surface-700'">
        图片 OCR
      </button>
    </div>

    <!-- 网页剪藏 -->
    <div v-if="tab === 'clip'" class="card p-5">
      <div class="flex items-center gap-2 mb-4">
        <input v-model="clipUrl" @keyup.enter="doClip" placeholder="粘贴网页链接，如 https://..."
          class="input flex-1" :disabled="clipping" />
        <button @click="doClip" :disabled="clipping || !clipUrl" class="btn-primary px-4 py-2 flex-shrink-0">
          <svg v-if="clipping" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
          <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.828 10.172a4 4 0 010 5.656l-4 4a4 4 0 01-5.656-5.656l2.172-2.172"/></svg>
          抓取
        </button>
      </div>
      <p v-if="clipError" class="text-xs text-red-500 mb-3">{{ clipError }}</p>

      <!-- 剪藏结果预览 -->
      <div v-if="clipResult" class="border border-hairline rounded-xl overflow-hidden">
        <div class="px-4 py-3 bg-surface-50 border-b border-hairline flex items-center justify-between">
          <p class="text-sm font-medium text-surface-800 truncate">{{ clipResult.title }}</p>
        </div>
        <div class="p-4 max-h-[300px] overflow-y-auto markdown-body text-sm" v-html="clipPreview"></div>
        <div class="px-4 py-3 border-t border-hairline flex items-center justify-between">
          <span class="text-[11px] text-surface-400">{{ clipResult.content.length }} 字符 · 保存为笔记</span>
          <button @click="saveClip" :disabled="saving" class="btn-primary px-4 py-1.5 text-xs">
            {{ saving ? '保存中...' : '保存为笔记' }}
          </button>
        </div>
      </div>
    </div>

    <!-- PDF 导入 -->
    <div v-else-if="tab === 'pdf'" class="card p-5">
      <!-- 选择文件 -->
      <div class="border-2 border-dashed border-surface-200 rounded-xl p-8 text-center cursor-pointer hover:border-primary-300 hover:bg-primary-50/30 transition-all"
        @click="pdfInputRef?.click()" @dragover.prevent @drop.prevent="onPdfDrop">
        <input ref="pdfInputRef" type="file" accept=".pdf" class="hidden" @change="onPdfChange" />
        <svg class="w-10 h-10 mx-auto mb-3 text-surface-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M9 17h6m-6-4h6m-6 4v3h6v-3"/>
        </svg>
        <p class="text-sm text-surface-500">点击选择 PDF 文件</p>
        <p class="text-xs text-surface-300 mt-1">或拖拽到此处 · 最大 30MB</p>
      </div>

      <!-- 解析进度/结果 -->
      <div v-if="pdfLoading" class="flex items-center justify-center gap-2 py-6 text-surface-400">
        <svg class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
        <span class="text-xs">正在解析 PDF...</span>
      </div>
      <p v-if="pdfError" class="text-xs text-red-500 mt-3">{{ pdfError }}</p>

      <div v-if="pdfResult" class="mt-4 border border-hairline rounded-xl overflow-hidden">
        <div class="px-4 py-3 bg-surface-50 border-b border-hairline flex items-center justify-between">
          <p class="text-sm font-medium text-surface-800 truncate">{{ pdfResult.title }}（{{ pdfResult.pages }} 页）</p>
        </div>
        <div class="p-4 max-h-[260px] overflow-y-auto text-xs text-surface-500 whitespace-pre-wrap leading-relaxed">{{ pdfResult.text.slice(0, 800) }}{{ pdfResult.text.length > 800 ? '...' : '' }}</div>
        <div class="px-4 py-3 border-t border-hairline flex items-center justify-between">
          <span class="text-[11px] text-surface-400">{{ pdfResult.chars }} 字符</span>
          <button @click="savePdf" :disabled="saving" class="btn-primary px-4 py-1.5 text-xs">
            {{ saving ? '保存中...' : '保存为笔记' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 图片 OCR -->
    <div v-else-if="tab === 'ocr'" class="card p-5">
      <!-- 上传 -->
      <div class="border-2 border-dashed border-surface-200 rounded-xl p-8 text-center cursor-pointer hover:border-primary-300 hover:bg-primary-50/30 transition-all"
        @click="ocrInputRef?.click()" @dragover.prevent @drop.prevent="onOcrDrop">
        <input ref="ocrInputRef" type="file" accept="image/*" class="hidden" @change="onOcrChange" />
        <svg class="w-10 h-10 mx-auto mb-3 text-surface-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/>
        </svg>
        <p class="text-sm text-surface-500">点击选择图片，识别其中的文字</p>
        <p class="text-xs text-surface-300 mt-1">支持 png/jpg/bmp/webp · 中英文识别 · 首次使用需加载模型（约几秒）</p>
      </div>

        <div v-if="ocrLoading" class="flex items-center justify-center gap-2 py-6 text-surface-400">
          <svg class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
          <span class="text-xs">正在识别文字...</span>
        </div>
        <p v-if="ocrError" class="text-xs text-red-500 mt-3">{{ ocrError }}</p>

        <div v-if="ocrResult" class="mt-4 border border-hairline rounded-xl overflow-hidden">
          <div class="p-4 max-h-[260px] overflow-y-auto text-xs text-surface-600 whitespace-pre-wrap leading-relaxed">{{ ocrResult.text }}</div>
          <div class="px-4 py-3 border-t border-hairline flex items-center justify-between">
            <span class="text-[11px] text-surface-400">{{ ocrResult.chars }} 字符</span>
            <button @click="saveOcr" :disabled="saving" class="btn-primary px-4 py-1.5 text-xs">
              {{ saving ? '保存中...' : '保存为笔记' }}
            </button>
          </div>
        </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { clipperApi, pdfApi, ocrApi } from '../api/learning'
import { notesApi } from '../api/notes'
import { renderMarkdown } from '../utils/markdown'

const router = useRouter()
const tab = ref('clip')

// OCR
const ocrLoading = ref(false)
const ocrError = ref('')
const ocrResult = ref(null)
const ocrInputRef = ref(null)

async function onOcrChange(e) {
  const file = e.target.files?.[0]
  if (file) await doOcr(file)
  e.target.value = ''
}

function onOcrDrop(e) {
  const file = e.dataTransfer?.files?.[0]
  if (file) doOcr(file)
}

async function doOcr(file) {
  ocrLoading.value = true
  ocrError.value = ''
  ocrResult.value = null
  try {
    ocrResult.value = await ocrApi.recognize(file)
  } catch (e) { ocrError.value = e.message }
  finally { ocrLoading.value = false }
}

async function saveOcr() {
  if (!ocrResult.value) return
  saving.value = true
  try {
    const content = `# OCR 识别\n\n> 来源：图片 OCR 识别\n\n${ocrResult.value.text}`
    const data = new FormData()
    data.append('title', 'OCR 识别内容')
    data.append('content', content)
    data.append('tags', 'OCR')
    const note = await notesApi.create(data)
    router.push(`/notes/${note.id}`)
  } finally { saving.value = false }
}

// 剪藏
const clipUrl = ref('')
const clipping = ref(false)
const clipError = ref('')
const clipResult = ref(null)
const clipPreview = computed(() => renderMarkdown(clipResult.value?.content || ''))

// PDF
const pdfInputRef = ref(null)
const pdfLoading = ref(false)
const pdfError = ref('')
const pdfResult = ref(null)

const saving = ref(false)

async function doClip() {
  if (!clipUrl.value.trim()) return
  clipping.value = true
  clipError.value = ''
  clipResult.value = null
  try {
    clipResult.value = await clipperApi.clip(clipUrl.value.trim())
  } catch (e) {
    clipError.value = e.message
  } finally {
    clipping.value = false
  }
}

async function saveClip() {
  if (!clipResult.value) return
  saving.value = true
  try {
    const content = `# ${clipResult.value.title}\n\n> 来源：[${clipResult.value.url}](${clipResult.value.url})\n\n${clipResult.value.content}`
    const data = new FormData()
    data.append('title', clipResult.value.suggestedTitle || '剪藏文章')
    data.append('content', content)
    data.append('tags', '剪藏')
    const note = await notesApi.create(data)
    router.push(`/notes/${note.id}`)
  } finally {
    saving.value = false
  }
}

async function onPdfChange(e) {
  const file = e.target.files?.[0]
  if (file) await parsePdf(file)
  e.target.value = ''
}

function onPdfDrop(e) {
  const file = e.dataTransfer?.files?.[0]
  if (file) parsePdf(file)
}

async function parsePdf(file) {
  pdfLoading.value = true
  pdfError.value = ''
  pdfResult.value = null
  try {
    pdfResult.value = await pdfApi.parse(file)
  } catch (e) {
    pdfError.value = e.message
  } finally {
    pdfLoading.value = false
  }
}

async function savePdf() {
  if (!pdfResult.value) return
  saving.value = true
  try {
    const content = `# ${pdfResult.value.title}\n\n> 来源：PDF 导入（${pdfResult.value.pages} 页）\n\n${pdfResult.value.text}`
    const data = new FormData()
    data.append('title', pdfResult.value.title)
    data.append('content', content)
    data.append('tags', 'PDF')
    const note = await notesApi.create(data)
    router.push(`/notes/${note.id}`)
  } finally {
    saving.value = false
  }
}
</script>
