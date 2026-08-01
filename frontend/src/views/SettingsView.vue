<template>
  <div class="page-container max-w-2xl">
    <h1 class="text-xl font-bold text-surface-900 mb-1">设置</h1>
    <p class="text-xs text-surface-400 mb-6">配置 AI 服务，启用智能问答与摘要</p>

    <!-- 配置状态 -->
    <div class="card p-4 mb-4 flex items-center justify-between">
      <div>
        <p class="text-sm font-medium text-surface-800">AI 服务状态</p>
        <p class="text-[11px] text-surface-400 mt-0.5">
          {{ config.configured ? `已配置 · ${config.model}` : '未配置，需要 API Key' }}
        </p>
      </div>
      <span class="px-2.5 py-1 rounded-full text-[11px] font-medium"
        :class="config.configured ? 'bg-emerald-50 text-emerald-600' : 'bg-amber-50 text-amber-600'">
        {{ config.configured ? '✓ 可用' : '待配置' }}
      </span>
    </div>

    <!-- API 配置表单 -->
    <div class="card p-5">
      <h2 class="text-sm font-semibold text-surface-800 mb-4">API 配置</h2>

      <div class="space-y-4">
        <div>
          <label class="block text-xs font-medium text-surface-600 mb-1.5">API Key</label>
          <input v-model="form.apiKey" type="password" placeholder="sk-..."
            class="input font-mono" />
          <p class="text-[11px] text-surface-400 mt-1">DeepSeek 平台申请：platform.deepseek.com</p>
        </div>

        <div>
          <label class="block text-xs font-medium text-surface-600 mb-1.5">接口地址</label>
          <input v-model="form.baseUrl" placeholder="https://api.deepseek.com"
            class="input font-mono" />
          <p class="text-[11px] text-surface-400 mt-1">OpenAI 兼容接口均可（DeepSeek / OpenAI / 通义千问）</p>
        </div>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-medium text-surface-600 mb-1.5">模型名称</label>
            <input v-model="form.model" placeholder="deepseek-chat" class="input font-mono" />
          </div>
          <div>
            <label class="block text-xs font-medium text-surface-600 mb-1.5">检索笔记数</label>
            <select v-model.number="form.maxContextNotes" class="input">
              <option :value="3">3 篇</option>
              <option :value="5">5 篇</option>
              <option :value="8">8 篇</option>
              <option :value="10">10 篇</option>
            </select>
          </div>
        </div>

        <div class="pt-2">
          <button @click="save" :disabled="saving" class="btn-primary px-5 py-2">
            <svg v-if="saving" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/>
            </svg>
            保存配置
          </button>
          <span v-if="saved" class="ml-3 text-xs text-emerald-600">✓ 已保存</span>
          <span v-if="error" class="ml-3 text-xs text-red-500">{{ error }}</span>
        </div>
      </div>
    </div>

    <!-- 访问密码 -->
    <div class="card p-5 mt-4">
      <div class="flex items-center justify-between mb-4">
        <div>
          <h2 class="text-sm font-semibold text-surface-800">访问密码</h2>
          <p class="text-[11px] text-surface-400 mt-0.5">保护你的知识库，防止外人访问</p>
        </div>
        <span class="px-2.5 py-1 rounded-full text-[11px] font-medium"
          :class="authStatus.enabled ? 'bg-emerald-50 text-emerald-600' : 'bg-surface-100 text-surface-500'">
          {{ authStatus.enabled ? '已启用' : '未启用' }}
        </span>
      </div>

      <div class="flex gap-2 mb-3">
        <input v-model="newPassword" type="password" placeholder="设置访问密码（至少 4 位）" class="input flex-1 font-mono" />
        <button @click="savePassword" :disabled="!newPassword.trim()" class="btn-primary px-4 py-2 text-xs flex-shrink-0">设置并启用</button>
      </div>

      <div v-if="authStatus.enabled" class="flex items-center justify-between pt-3 border-t border-hairline">
        <span class="text-[11px] text-surface-400">登录已启用，访问知识库需要输入密码</span>
        <button @click="disableAuth" class="btn-secondary px-3 py-1 text-xs">禁用登录</button>
      </div>
      <p v-if="authMsg" class="text-xs mt-2" :class="authMsg.includes('成功') ? 'text-emerald-600' : 'text-red-500'">{{ authMsg }}</p>
    </div>

    <!-- 数据管理 -->
    <div class="card p-5 mt-4">
      <h2 class="text-sm font-semibold text-surface-800 mb-4">数据管理</h2>
      <div class="flex flex-wrap gap-3">
        <button @click="exportAll" :disabled="exporting" class="btn-secondary px-4 py-2 text-xs">
          <svg v-if="exporting" class="w-3.5 h-3.5 animate-spin" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
          <svg v-else class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/></svg>
          {{ exporting ? '导出中...' : '导出全部笔记' }}
        </button>
        <button @click="importInputRef?.click()" :disabled="importing" class="btn-secondary px-4 py-2 text-xs">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"/></svg>
          {{ importing ? '导入中...' : '导入笔记包' }}
        </button>
        <input ref="importInputRef" type="file" accept=".zip" class="hidden" @change="importZip" />
      </div>
      <p v-if="importMsg" class="text-xs mt-3" :class="importMsg.includes('成功') ? 'text-emerald-600' : 'text-red-500'">{{ importMsg }}</p>
      <p class="text-[11px] text-surface-400 mt-3">导出会打包全部 Markdown 笔记和附件，用于备份或迁移。导入支持之前导出的 zip 包。</p>
    </div>

    <!-- 使用说明 -->
    <div class="card p-5 mt-4">
      <h2 class="text-sm font-semibold text-surface-800 mb-3">如何使用 AI 功能</h2>
      <div class="space-y-2.5 text-xs text-surface-500">
        <div class="flex gap-2">
          <span class="text-primary-500 font-semibold flex-shrink-0">1.</span>
          填入 API Key 并保存
        </div>
        <div class="flex gap-2">
          <span class="text-primary-500 font-semibold flex-shrink-0">2.</span>
          侧边栏点「AI 助手」，向你的知识库提问
        </div>
        <div class="flex gap-2">
          <span class="text-primary-500 font-semibold flex-shrink-0">3.</span>
          打开任意笔记，点顶部「AI 摘要」一键提炼
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { aiApi } from '../api/ai'
import { exportApi } from '../api/learning'
import { authApi } from '../api/auth'

// 访问密码
const authStatus = ref({ enabled: false })
const newPassword = ref('')
const authMsg = ref('')

async function loadAuthStatus() {
  try {
    authStatus.value = await authApi.status()
  } catch (e) { console.error(e) }
}

async function savePassword() {
  authMsg.value = ''
  try {
    const result = await authApi.setup(newPassword.value, true)
    authStatus.value.enabled = true
    authMsg.value = '设置成功，登录已启用'
    newPassword.value = ''
  } catch (e) { authMsg.value = e.message }
}

async function disableAuth() {
  authMsg.value = ''
  try {
    await authApi.disable()
    authStatus.value.enabled = false
    authMsg.value = '已禁用登录保护'
  } catch (e) { authMsg.value = e.message }
}

const config = ref({ configured: false, baseUrl: '', model: '', maxContextNotes: 5 })
const form = ref({ apiKey: '', baseUrl: 'https://api.deepseek.com', model: 'deepseek-chat', maxContextNotes: 5 })
const saving = ref(false)
const saved = ref(false)
const error = ref('')

// 数据管理
const exporting = ref(false)
const importing = ref(false)
const importMsg = ref('')
const importInputRef = ref(null)

async function exportAll() {
  exporting.value = true
  importMsg.value = ''
  try {
    const blob = await exportApi.exportAll()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `知识库导出_${new Date().toISOString().slice(0, 16).replace(/[T:]/g, '')}.zip`
    a.click()
    URL.revokeObjectURL(url)
    importMsg.value = '导出成功'
  } catch (e) {
    importMsg.value = `导出失败: ${e.message}`
  } finally { exporting.value = false }
}

async function importZip(e) {
  const file = e.target.files?.[0]
  e.target.value = ''
  if (!file) return
  importing.value = true
  importMsg.value = ''
  try {
    const result = await exportApi.importZip(file)
    importMsg.value = result.message || '导入成功'
  } catch (err) {
    importMsg.value = err.message || '导入失败'
  } finally { importing.value = false }
}

onMounted(async () => {
  try {
    const cfg = await aiApi.getConfig()
    config.value = cfg
    form.value.baseUrl = cfg.baseUrl || 'https://api.deepseek.com'
    form.value.model = cfg.model || 'deepseek-chat'
    form.value.maxContextNotes = cfg.maxContextNotes || 5
  } catch (e) {
    error.value = e.message
  }
  loadAuthStatus()
})

async function save() {
  saving.value = true
  saved.value = false
  error.value = ''
  try {
    const data = {
      base_url: form.value.baseUrl || 'https://api.deepseek.com',
      model: form.value.model || 'deepseek-chat',
      max_context_notes: form.value.maxContextNotes || 5,
    }
    if (form.value.apiKey.trim()) data.api_key = form.value.apiKey.trim()
    const result = await aiApi.saveConfig(data)
    config.value.configured = result.configured
    config.value.model = result.model
    saved.value = true
    setTimeout(() => saved.value = false, 2000)
  } catch (e) {
    error.value = e.message
  } finally {
    saving.value = false
  }
}
</script>
