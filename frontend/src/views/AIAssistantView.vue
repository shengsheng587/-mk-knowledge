<template>
  <div class="flex-1 flex flex-col">
    <!-- 顶部 -->
    <div class="flex items-center justify-between px-5 py-2.5 border-b border-hairline bg-card">
      <div>
        <h1 class="text-sm font-bold text-surface-900">AI 助手</h1>
        <p class="text-[11px] text-surface-400 mt-0.5">基于你的知识库回答问题</p>
      </div>
      <router-link to="/settings" class="btn-secondary px-2.5 py-1 text-[11px]">AI 设置</router-link>
    </div>

    <!-- 消息区 -->
    <div ref="scrollArea" class="flex-1 overflow-y-auto px-5 py-5">
      <div class="max-w-2xl mx-auto space-y-4">
        <!-- 欢迎消息 -->
        <div v-if="messages.length === 0" class="text-center py-10 text-surface-400">
          <svg class="w-10 h-10 mx-auto mb-3 text-surface-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
          </svg>
          <p class="text-sm">向你的知识库提问</p>
          <p class="text-xs text-surface-300 mt-1">例如：「数据结构」讲的是什么？</p>
        </div>

        <!-- 对话消息 -->
        <div v-for="(msg, i) in messages" :key="i" class="flex" :class="msg.role === 'user' ? 'justify-end' : 'justify-start'">
          <div class="max-w-[85%]" :class="msg.role === 'user' ? 'text-right' : 'text-left'">
            <div v-if="msg.role === 'user'" class="inline-block bg-primary-600 text-white rounded-2xl rounded-br-md px-4 py-2.5 text-sm text-left whitespace-pre-wrap">
              {{ msg.content }}
            </div>
            <div v-else class="bg-card border border-hairline rounded-2xl rounded-bl-md px-4 py-3 text-sm text-surface-700">
              <div v-if="msg.loading" class="flex items-center gap-2 text-surface-400">
                <svg class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/>
                </svg>
                正在思考...
              </div>
              <div v-else class="whitespace-pre-wrap leading-relaxed">{{ msg.content }}</div>

              <!-- 来源 -->
              <div v-if="msg.sources?.length" class="mt-3 pt-2.5 border-t border-hairline">
                <p class="text-[10px] text-surface-400 uppercase tracking-wider mb-1.5">资料来源</p>
                <div class="flex flex-wrap gap-1.5">
                  <router-link v-for="s in msg.sources" :key="s.id" :to="`/notes/${s.id}`"
                    class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[11px] bg-surface-50 text-surface-600 hover:bg-primary-50 hover:text-primary-600 transition-colors">
                    📄 {{ s.title }}
                  </router-link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 输入区 -->
    <div class="px-5 py-3 border-t border-hairline bg-card">
      <div class="max-w-2xl mx-auto">
        <!-- 未配置提示 -->
        <div v-if="!configured" class="mb-2 px-3 py-2 bg-amber-50 text-amber-700 rounded-lg text-xs flex items-center justify-between">
          <span>尚未配置 AI，无法回答问题</span>
          <router-link to="/settings" class="text-amber-700 font-semibold underline">去配置 →</router-link>
        </div>

        <div class="flex items-end gap-2">
          <textarea v-model="input" @keydown.enter.exact.prevent="send" rows="1"
            placeholder="向你的知识库提问..."
            class="input flex-1 resize-none py-2.5"
            :disabled="!configured || loading"
          ></textarea>
          <button @click="send" :disabled="!configured || loading || !input.trim()"
            class="btn-primary px-4 py-2.5 flex-shrink-0">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"/>
            </svg>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { nextTick, onMounted, ref } from 'vue'
import { aiApi } from '../api/ai'

const messages = ref([])
const input = ref('')
const loading = ref(false)
const configured = ref(false)
const scrollArea = ref(null)

onMounted(async () => {
  try {
    const cfg = await aiApi.getConfig()
    configured.value = cfg.configured
  } catch (e) {
    console.error(e)
  }
})

async function send() {
  const question = input.value.trim()
  if (!question || loading.value) return

  messages.value.push({ role: 'user', content: question })
  messages.value.push({ role: 'assistant', loading: true, content: '', sources: [] })
  input.value = ''
  loading.value = true
  scrollToBottom()

  try {
    const result = await aiApi.query(question)
    const last = messages.value[messages.value.length - 1]
    last.content = result.answer
    last.loading = false
    last.sources = result.sources || []
  } catch (e) {
    const last = messages.value[messages.value.length - 1]
    last.loading = false
    last.content = `⚠️ ${e.message}`
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

function scrollToBottom() {
  nextTick(() => {
    if (scrollArea.value) scrollArea.value.scrollTop = scrollArea.value.scrollHeight
  })
}
</script>
