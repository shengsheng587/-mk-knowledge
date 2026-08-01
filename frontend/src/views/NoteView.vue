<template>
  <div class="flex-1 flex flex-col">
    <!-- 工具栏 -->
    <div class="flex items-center justify-between px-5 py-2.5 border-b border-hairline bg-card">
      <div class="flex items-center gap-2">
        <button @click="goBack" class="btn-ghost px-2 py-1.5 rounded-lg">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"/>
          </svg>
        </button>
        <span class="w-px h-4 bg-surface-200"></span>
        <span class="text-xs text-surface-400">{{ note?.categoryName || '未分类' }}</span>
        <span v-if="note?.wordCount" class="text-xs text-surface-300">·</span>
        <span v-if="note?.wordCount" class="text-xs text-surface-400">{{ note.wordCount }} 字</span>
      </div>
      <div class="flex items-center gap-1">
        <button @click="togglePin" class="btn-ghost px-2 py-1.5 rounded-lg" :title="note?.isPinned ? '取消置顶' : '置顶'">
          <svg class="w-4 h-4" :class="note?.isPinned ? 'text-amber-400' : 'text-surface-400'" fill="currentColor" viewBox="0 0 24 24">
            <path d="M16 12V4h1a1 1 0 000-2H7a1 1 0 000 2h1v8l-2 2.5V14h12v.5L16 12z"/>
          </svg>
        </button>
        <button @click="aiSummarize" class="btn-ghost px-2 py-1.5 rounded-lg text-primary-500 hover:text-primary-600" title="AI 摘要">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"/>
          </svg>
        </button>
        <!-- AI 翻译 -->
        <button @click="openTranslate" class="btn-ghost px-2 py-1.5 rounded-lg text-primary-500 hover:text-primary-600" title="AI 翻译">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 5h12M9 3v2m1.048 9.5A18.022 18.022 0 016.412 9m6.088 9h7M11 21l5-10 5 10M12.751 5C11.783 10.77 8.07 15.61 3 18.129"/>
          </svg>
        </button>
        <!-- AI 自测 -->
        <button @click="openQuiz" class="btn-ghost px-2 py-1.5 rounded-lg text-primary-500 hover:text-primary-600" title="AI 自测">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"/>
          </svg>
        </button>
        <!-- 待复盘 -->
        <button @click="toggleReview" class="btn-ghost px-2 py-1.5 rounded-lg" :title="note?.reviewStatus ? '取消待复盘' : '标记待复盘'">
          <svg class="w-4 h-4" :class="note?.reviewStatus ? 'text-emerald-500' : 'text-surface-400'" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/>
          </svg>
        </button>
        <!-- 历史版本 -->
        <button @click="openVersions" class="btn-ghost px-2 py-1.5 rounded-lg" title="历史版本">
          <svg class="w-4 h-4 text-surface-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
          </svg>
        </button>
        <button @click="editNote" class="btn-primary px-3 py-1.5 text-xs">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/>
          </svg>
          编辑
        </button>
        <button @click="confirmDelete" class="btn-ghost px-2 py-1.5 rounded-lg hover:text-red-500" title="删除">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
          </svg>
        </button>
      </div>
    </div>

    <!-- 内容 -->
    <div class="flex-1 overflow-y-auto">
      <div v-if="store.loading" class="max-w-2xl mx-auto px-8 py-8">
        <div class="skeleton h-7 w-2/3 mb-4"></div>
        <div class="skeleton h-4 w-full mb-2" v-for="i in 6" :key="i"></div>
      </div>

      <div v-else-if="note" class="max-w-2xl mx-auto px-8 py-8">
        <h1 class="text-2xl font-bold text-surface-900 mb-3 leading-snug">{{ note.title }}</h1>

        <div class="flex items-center gap-3 text-xs text-surface-400 mb-5 pb-5 border-b border-hairline flex-wrap">
          <span>{{ formatDate(note.createdAt) }}</span>
          <span v-if="note.updatedAt !== note.createdAt">更新于 {{ formatDate(note.updatedAt) }}</span>
          <span v-if="note.reviewStatus" class="inline-flex items-center gap-1 text-emerald-500 bg-emerald-50 px-2 py-0.5 rounded-full">
            <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/></svg>
            待复盘<span v-if="note.reviewDate"> {{ note.reviewDate }}</span>
          </span>
          <!-- 来源 -->
          <span v-if="note.source" class="inline-flex items-center gap-1 text-surface-500 bg-surface-50 px-2 py-0.5 rounded-full max-w-full">
            <svg class="w-3 h-3 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.828 10.172a4 4 0 010 5.656l-4 4a4 4 0 01-5.656-5.656l2.172-2.172m10.828-5.656a4 4 0 00-5.656-5.656l-4 4a4 4 0 005.656 5.656l2.172-2.172"/></svg>
            <span class="truncate">{{ sourceTypeIcon }} {{ note.source }}</span>
          </span>
        </div>

        <div v-if="note.tags?.length" class="flex flex-wrap gap-1.5 mb-5">
          <router-link v-for="tag in note.tags" :key="tag.id"
            :to="{ path: '/search', query: { tag: tag.name } }"
            class="tag bg-primary-50/60 text-primary-600 hover:bg-primary-100 transition-colors text-[11px]">
            #{{ tag.name }}
          </router-link>
        </div>

        <div class="markdown-body" v-html="noteHtml" @click="onContentClick"></div>

        <!-- 编辑入口 -->
        <div class="mt-8 pt-6 border-t border-hairline flex items-center justify-center">
          <button @click="editNote" class="btn-secondary px-6 py-2 text-sm group">
            <svg class="w-4 h-4 text-surface-400 group-hover:text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/>
            </svg>
            编辑这篇文章
          </button>
        </div>

        <!-- 反向链接 -->
        <div v-if="note.backlinks?.length" class="mt-8 pt-5 border-t border-hairline">
          <p class="text-xs font-semibold text-surface-400 uppercase tracking-widest mb-3">
            被 {{ note.backlinks.length }} 篇笔记引用
          </p>
          <div class="flex flex-wrap gap-2">
            <router-link v-for="bl in note.backlinks" :key="bl.id" :to="`/notes/${bl.id}`"
              class="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs
                     bg-surface-50 text-surface-600 hover:bg-primary-50 hover:text-primary-600 transition-colors">
              <svg class="w-3 h-3 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.828 10.172a4 4 0 010 5.656l-4 4a4 4 0 01-5.656-5.656l2.172-2.172m10.828-5.656a4 4 0 00-5.656-5.656l-4 4a4 4 0 005.656 5.656l2.172-2.172"/>
              </svg>
              {{ bl.title }}
            </router-link>
          </div>
        </div>
      </div>

      <div v-else class="text-center py-16 text-surface-400">
        <svg class="w-8 h-8 mx-auto mb-3 text-surface-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 9v2m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
        </svg>
        <p class="text-sm mb-3">笔记不存在</p>
        <button @click="router.push('/notes')" class="btn-secondary px-4 py-1.5 text-xs">返回列表</button>
      </div>
    </div>

    <!-- 大纲面板 -->
    <aside v-if="outline.length" class="fixed right-4 top-16 w-52 max-h-[60vh] overflow-y-auto py-2 px-2 z-20">
      <p class="text-[10px] font-semibold text-surface-400 uppercase tracking-widest mb-2 px-1">大纲</p>
      <nav class="space-y-0.5">
        <button v-for="item in visibleOutline" :key="item.id"
          @click="scrollToHeading(item.id)"
          class="block w-full text-left truncate rounded px-2 py-1 transition-colors hover:bg-surface-100 hover:text-primary-600"
          :class="[item.level === 2 ? 'text-xs font-medium text-surface-700' : 'text-[11px] text-surface-400']"
          :style="{ paddingLeft: `${12 + (item.level - 2) * 12}px` }">
          {{ item.title }}
        </button>
      </nav>
    </aside>

    <!-- 删除确认 -->
    <div v-if="showDeleteModal" class="fixed inset-0 bg-black/30 flex items-center justify-center z-50" @click.self="showDeleteModal = false">
      <div class="bg-card rounded-xl shadow-xl p-5 max-w-xs mx-4">
        <h3 class="text-sm font-semibold text-surface-900 mb-2">确认删除</h3>
        <p class="text-xs text-surface-500 mb-5">确定删除「{{ note?.title }}」？此操作不可恢复。</p>
        <div class="flex justify-end gap-2">
          <button @click="showDeleteModal = false" class="btn-secondary px-3 py-1.5 text-xs">取消</button>
          <button @click="deleteNote" class="btn-danger px-3 py-1.5 text-xs">删除</button>
        </div>
      </div>
    </div>

    <!-- AI 摘要弹窗 -->
    <div v-if="showSummaryModal" class="fixed inset-0 bg-black/30 flex items-center justify-center z-50" @click.self="showSummaryModal = false">
      <div class="bg-card rounded-xl shadow-xl p-5 max-w-lg w-full mx-4 max-h-[70vh] flex flex-col">
        <div class="flex items-center justify-between mb-3">
          <h3 class="text-sm font-semibold text-surface-900 flex items-center gap-1.5">
            <svg class="w-4 h-4 text-primary-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"/>
            </svg>
            AI 摘要
          </h3>
          <button @click="showSummaryModal = false" class="text-surface-400 hover:text-surface-600"><svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>
        </div>
        <div class="flex-1 overflow-y-auto min-h-0">
          <div v-if="summaryLoading" class="flex items-center gap-2 text-surface-400 py-6 justify-center">
            <svg class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/>
            </svg>
            <span class="text-xs">正在提炼要点...</span>
          </div>
          <div v-else-if="summaryError" class="text-xs text-red-500 py-6 text-center">{{ summaryError }}</div>
          <div v-else-if="summary" class="text-sm text-surface-700 whitespace-pre-wrap leading-relaxed">{{ summary }}</div>
        </div>
      </div>
    </div>

    <!-- 历史版本弹窗 -->
    <div v-if="showVersionsModal" class="fixed inset-0 bg-black/30 flex items-center justify-center z-50" @click.self="closeVersions">
      <div class="bg-card rounded-xl shadow-xl p-5 max-w-3xl w-full mx-4 max-h-[80vh] flex flex-col">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-sm font-semibold text-surface-900 flex items-center gap-1.5">
            <svg class="w-4 h-4 text-surface-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
            历史版本（{{ versions.length }}）
          </h3>
          <button @click="closeVersions" class="text-surface-400 hover:text-surface-600"><svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>
        </div>

        <div class="flex flex-1 gap-4 min-h-0">
          <!-- 版本列表 -->
          <div class="w-48 flex-shrink-0 border-r border-hairline pr-3 overflow-y-auto space-y-1">
            <button v-for="v in versions" :key="v.id" @click="selectVersion(v)"
              class="w-full text-left px-3 py-2 rounded-lg transition-colors"
              :class="selectedVersion?.id === v.id ? 'bg-primary-50 text-primary-600' : 'hover:bg-surface-50 text-surface-600'">
              <p class="text-xs font-medium">v{{ v.versionNum }}</p>
              <p class="text-[10px] text-surface-400">{{ formatDate(v.createdAt) }}</p>
            </button>
            <p v-if="versions.length === 0" class="text-xs text-surface-300 py-4 text-center">暂无历史版本</p>
          </div>

          <!-- 版本内容预览 -->
          <div class="flex-1 overflow-y-auto min-h-0">
            <div v-if="selectedVersion" class="markdown-body text-sm" v-html="versionHtml"></div>
            <div v-else class="text-center text-surface-300 py-10 text-xs">选择一个版本查看内容</div>
          </div>
        </div>

        <!-- 操作栏 -->
        <div v-if="selectedVersion" class="flex items-center justify-between mt-4 pt-3 border-t border-hairline">
          <span class="text-[11px] text-surface-400">恢复后将覆盖当前内容（当前内容会存为新版本）</span>
          <div class="flex gap-2">
            <button @click="closeVersions" class="btn-secondary px-4 py-1.5 text-xs">关闭</button>
            <button @click="restoreVersion" :disabled="restoring" class="btn-primary px-4 py-1.5 text-xs">
              {{ restoring ? '恢复中...' : `恢复到 v${selectedVersion.versionNum}` }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- AI 翻译弹窗 -->
    <div v-if="showTranslateModal" class="fixed inset-0 bg-black/30 flex items-center justify-center z-50" @click.self="showTranslateModal = false">
      <div class="bg-card rounded-xl shadow-xl p-5 max-w-xl w-full mx-4 max-h-[75vh] flex flex-col">
        <div class="flex items-center justify-between mb-3">
          <h3 class="text-sm font-semibold text-surface-900 flex items-center gap-1.5">
            <svg class="w-4 h-4 text-primary-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 5h12M9 3v2m1.048 9.5A18.022 18.022 0 016.412 9m6.088 9h7M11 21l5-10 5 10M12.751 5C11.783 10.77 8.07 15.61 3 18.129"/></svg>
            AI 翻译
            <span class="text-[10px] text-surface-400 font-normal ml-1">{{ translateSourceNote ? '（选中内容）' : '（全文）' }}</span>
          </h3>
          <button @click="showTranslateModal = false" class="text-surface-400 hover:text-surface-600"><svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>
        </div>
        <div class="flex items-center gap-2 mb-3">
          <select v-model="translateLang" class="text-xs border border-hairline rounded-lg px-2 py-1.5 bg-card text-surface-500 focus:outline-none">
            <option value="中文">→ 中文</option>
            <option value="英文">→ English</option>
            <option value="韩语">→ 한국어</option>
            <option value="日语">→ 日本語</option>
          </select>
          <button @click="doTranslate" :disabled="translating" class="btn-primary px-3 py-1.5 text-xs">
            {{ translating ? '翻译中...' : '翻译' }}
          </button>
        </div>
        <div class="flex-1 overflow-y-auto space-y-3 min-h-0">
          <div v-if="translateOriginal" class="text-xs text-surface-400 bg-surface-50 rounded-lg p-3 whitespace-pre-wrap max-h-[120px] overflow-y-auto">{{ translateOriginal }}</div>
          <div v-if="translateResult" class="text-sm text-surface-700 leading-relaxed whitespace-pre-wrap">{{ translateResult }}</div>
          <div v-else-if="translating" class="text-xs text-surface-400 text-center py-6">翻译中，请稍候...</div>
          <div v-if="translateError" class="text-xs text-red-500">{{ translateError }}</div>
        </div>
      </div>
    </div>

    <!-- AI 自测弹窗 -->
    <div v-if="showQuizModal" class="fixed inset-0 bg-black/30 flex items-center justify-center z-50" @click.self="showQuizModal = false">
      <div class="bg-card rounded-xl shadow-xl p-5 max-w-2xl w-full mx-4 max-h-[80vh] flex flex-col">
        <div class="flex items-center justify-between mb-3">
          <h3 class="text-sm font-semibold text-surface-900 flex items-center gap-1.5">
            <svg class="w-4 h-4 text-primary-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"/></svg>
            AI 自测
          </h3>
          <button @click="showQuizModal = false" class="text-surface-400 hover:text-surface-600"><svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>
        </div>
        <div class="flex items-center gap-2 mb-2">
          <select v-model="quizType" class="text-xs border border-hairline rounded-lg px-2 py-1.5 bg-card text-surface-500 focus:outline-none">
            <option value="choice">选择题（含干扰项）</option>
            <option value="judge">判断题</option>
            <option value="explain">名词解释（含易错点）</option>
            <option value="short">简答题（含易错点）</option>
          </select>
          <button @click="doQuiz" :disabled="quizzing" class="btn-primary px-3 py-1.5 text-xs">
            {{ quizzing ? '生成中...' : '生成题目' }}
          </button>
        </div>
        <p class="text-[10px] text-surface-400 mb-2">💡 答案默认隐藏，点击「查看答案」展开</p>
        <div class="flex-1 overflow-y-auto min-h-0">
          <div v-if="quizResult" class="markdown-body text-sm" v-html="quizHtml"></div>
          <div v-else-if="quizzing" class="text-xs text-surface-400 text-center py-8">正在根据笔记内容出题...</div>
          <div v-if="quizError" class="text-xs text-red-500">{{ quizError }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useNotesStore } from '../stores/notes'
import { renderMarkdown, extractOutline } from '../utils/markdown'
import { aiApi } from '../api/ai'
import { notesApi } from '../api/notes'

const route = useRoute()
const router = useRouter()
const store = useNotesStore()

const note = ref(null)
const showDeleteModal = ref(false)
const noteHtml = computed(() => renderMarkdown(note.value?.content || ''))

// AI 摘要
const showSummaryModal = ref(false)
const summary = ref('')
const summaryLoading = ref(false)
const summaryError = ref('')

async function aiSummarize() {
  if (!note.value) return
  showSummaryModal.value = true
  summary.value = ''
  summaryError.value = ''
  summaryLoading.value = true
  try {
    const result = await aiApi.summarize(note.value.id)
    summary.value = result.summary
  } catch (e) {
    summaryError.value = e.message
  } finally {
    summaryLoading.value = false
  }
}

// 历史版本
const showVersionsModal = ref(false)
const versions = ref([])
const selectedVersion = ref(null)
const versionHtml = ref('')
const restoring = ref(false)

async function openVersions() {
  if (!note.value) return
  showVersionsModal.value = true
  versions.value = []
  selectedVersion.value = null
  try {
    const data = await notesApi.listVersions(note.value.id)
    versions.value = data.versions || []
    if (versions.value.length) selectVersion(versions.value[0])
  } catch (e) { console.error(e) }
}

function closeVersions() { showVersionsModal.value = false }

async function selectVersion(v) {
  selectedVersion.value = v
  try {
    const detail = await notesApi.getVersion(v.id)
    versionHtml.value = renderMarkdown(detail.content || '')
  } catch (e) { console.error(e) }
}

async function restoreVersion() {
  if (!selectedVersion.value) return
  restoring.value = true
  try {
    await notesApi.restoreVersion(selectedVersion.value.id)
    showVersionsModal.value = false
    // 重新加载笔记
    loadNote()
  } catch (e) { console.error(e) } finally { restoring.value = false }
}

// 待复盘
async function toggleReview() {
  if (!note.value) return
  const isReview = note.value.reviewStatus ? 0 : 1
  const today = new Date().toISOString().slice(0, 10)
  // 简单：待复盘默认 7 天后复习
  const nextDate = new Date()
  nextDate.setDate(nextDate.getDate() + 7)
  const reviewDate = isReview ? nextDate.toISOString().slice(0, 10) : ''
  const data = new FormData()
  data.append('review_status', isReview)
  data.append('review_date', reviewDate)
  await store.updateNote(route.params.id, data)
  if (note.value) {
    note.value.reviewStatus = isReview
    note.value.reviewDate = reviewDate
  }
}

const sourceTypeIcon = computed(() => {
  const icons = { book: '📖', course: '🎓', link: '🔗', other: '📝' }
  return icons[note.value?.sourceType] || '📎'
})

// AI 翻译
const showTranslateModal = ref(false)
const translateLang = ref('中文')
const translateOriginal = ref('')
const translateResult = ref('')
const translateError = ref('')
const translating = ref(false)
const translateSourceNote = ref(false)

function getSelectedText() {
  const sel = window.getSelection?.()
  const text = sel?.toString().trim()
  return text || ''
}

function openTranslate() {
  if (!note.value) return
  showTranslateModal.value = true
  translateResult.value = ''
  translateError.value = ''
  const selected = getSelectedText()
  if (selected && selected.length > 2) {
    translateSourceNote.value = true
    translateOriginal.value = selected
  } else {
    translateSourceNote.value = false
    translateOriginal.value = note.value.content?.slice(0, 3000) || ''
  }
}

async function doTranslate() {
  if (!translateOriginal.value) return
  translating.value = true
  translateError.value = ''
  translateResult.value = ''
  try {
    const result = await aiApi.translate(translateOriginal.value, translateLang.value)
    translateResult.value = result.translated
  } catch (e) {
    translateError.value = e.message
  } finally { translating.value = false }
}

// AI 自测
const showQuizModal = ref(false)
const quizType = ref('choice')
const quizResult = ref('')
const quizError = ref('')
const quizzing = ref(false)
const quizHtml = computed(() => renderMarkdown(quizResult.value || ''))

function openQuiz() {
  if (!note.value) return
  showQuizModal.value = true
  quizResult.value = ''
  quizError.value = ''
}

async function doQuiz() {
  if (!note.value) return
  quizzing.value = true
  quizError.value = ''
  quizResult.value = ''
  try {
    const result = await aiApi.quiz(note.value.id, quizType.value)
    quizResult.value = result.questions
  } catch (e) {
    quizError.value = e.message
  } finally { quizzing.value = false }
}

// 大纲
const outline = computed(() => extractOutline(note.value?.content || ''))
const visibleOutline = computed(() => outline.value.filter(i => i.level >= 2 && i.level <= 4))

function scrollToHeading(id) {
  const el = document.getElementById(id)
  if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

// 双链点击跳转（支持块级引用锚点）
function onContentClick(e) {
  const el = e.target.closest?.('.wikilink')
  if (!el) return
  e.preventDefault()
  const title = decodeURIComponent(el.dataset.wikilink || '')
  const anchor = el.dataset.anchor ? decodeURIComponent(el.dataset.anchor) : ''
  const match = store.notes.find(n => n.title === title)
  if (match) {
    if (anchor) router.push({ path: `/notes/${match.id}`, query: { anchor } })
    else router.push(`/notes/${match.id}`)
  } else {
    router.push({ path: '/search', query: { q: title } })
  }
}

// 跳转到锚点（块级引用定位）
function scrollToAnchor(anchor) {
  if (!anchor) return
  setTimeout(() => {
    const headings = document.querySelectorAll('.markdown-body h1, .markdown-body h2, .markdown-body h3, .markdown-body h4')
    for (const h of headings) {
      if (h.textContent.trim() === anchor) {
        h.scrollIntoView({ behavior: 'smooth', block: 'start' })
        h.classList.add('anchor-highlight')
        setTimeout(() => h.classList.remove('anchor-highlight'), 2000)
        return
      }
    }
  }, 100)
}

function loadNote() {
  store.fetchNotes()  // 加载所有笔记用于解析双链
  store.fetchNote(route.params.id).then(d => note.value = d)
}
function editNote() { router.push(`/notes/${route.params.id}/edit`) }
function goBack() { router.push('/notes') }
function formatDate(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}
function confirmDelete() { showDeleteModal.value = true }
async function deleteNote() {
  await store.deleteNote(route.params.id)
  showDeleteModal.value = false
  store.fetchRecent(); store.fetchStats()
  router.push('/notes')
}
async function togglePin() {
  await store.togglePin(route.params.id)
  if (note.value) note.value.isPinned = !note.value.isPinned
}

onMounted(loadNote)
watch(() => route.params.id, loadNote)
watch(() => route.query.anchor, (anchor) => {
  if (anchor && note.value) scrollToAnchor(anchor)
})
</script>
