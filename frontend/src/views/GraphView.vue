<template>
  <div class="flex-1 flex flex-col">
    <!-- 顶部栏 -->
    <div class="flex items-center justify-between px-5 py-2.5 border-b border-hairline bg-card">
      <div>
        <h1 class="text-sm font-bold text-surface-900">知识图谱</h1>
        <p class="text-[11px] text-surface-400 mt-0.5">
          {{ graphData.total || 0 }} 篇笔记 · {{ graphData.edges?.length || 0 }} 条链接
          <span v-if="graphData.isolated" class="ml-1 text-surface-300">· {{ graphData.isolated }} 篇未关联</span>
        </p>
      </div>
      <div class="flex items-center gap-2 text-[11px] text-surface-400">
        <span class="hidden md:inline">🖱️ 拖拽移动 · 滚轮缩放 · 点击跳转</span>
        <button @click="loadGraph" class="btn-secondary px-2.5 py-1 text-[11px]">刷新</button>
      </div>
    </div>

    <!-- 图谱画布 -->
    <div class="flex-1 relative bg-canvas">
      <!-- 加载中 -->
      <div v-if="loading" class="absolute inset-0 flex items-center justify-center">
        <div class="flex flex-col items-center gap-2 text-surface-400">
          <svg class="w-6 h-6 animate-spin" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="3"/>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/>
          </svg>
          <span class="text-xs">加载图谱...</span>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-else-if="graphData.nodes?.length === 0" class="absolute inset-0 flex flex-col items-center justify-center text-surface-300">
        <svg class="w-10 h-10 mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M3 5a2 2 0 012-2h6a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2V5zm8 8a2 2 0 012-2h6a2 2 0 012 2v6a2 2 0 01-2 2h-6a2 2 0 01-2-2v-6z"/>
        </svg>
        <p class="text-sm mb-1">还没有任何笔记</p>
        <p class="text-xs text-surface-400 mb-4">写几篇笔记并用 [[笔记名]] 连接它们吧</p>
        <router-link to="/notes/new" class="btn-primary px-4 py-1.5 text-xs">新建笔记</router-link>
      </div>

      <!-- vis-network 容器 -->
      <div v-show="!loading && graphData.nodes?.length" ref="graphContainer" class="w-full h-full"></div>
    </div>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Network } from 'vis-network'
import 'vis-network/styles/vis-network.css'
import { graphApi } from '../api/graph'

const router = useRouter()
const graphContainer = ref(null)
const loading = ref(false)
const graphData = ref({ nodes: [], edges: [] })
let network = null

// 分类 → 颜色映射
const CATEGORY_COLORS = [
  { border: '#6366f1', background: '#818cf8', highlight: '#4f46e5' },
  { border: '#10b981', background: '#34d399', highlight: '#059669' },
  { border: '#f59e0b', background: '#fbbf24', highlight: '#d97706' },
  { border: '#ec4899', background: '#f472b6', highlight: '#db2777' },
  { border: '#06b6d4', background: '#22d3ee', highlight: '#0891b2' },
  { border: '#8b5cf6', background: '#a78bfa', highlight: '#7c3aed' },
]

function colorForCategory(name) {
  if (!name) return CATEGORY_COLORS[0]
  let hash = 0
  for (const ch of name) hash = (hash * 31 + ch.charCodeAt(0)) % 997
  return CATEGORY_COLORS[hash % CATEGORY_COLORS.length]
}

async function loadGraph() {
  loading.value = true
  try {
    const data = await graphApi.get()
    graphData.value = data

    await new Promise(resolve => setTimeout(resolve, 50))  // 等容器渲染

    if (!graphContainer.value) return
    const nodes = data.nodes.map(n => ({
      id: n.id,
      label: n.title.length > 12 ? n.title.slice(0, 12) + '…' : n.title,
      title: `${n.title}${n.categoryName ? ' (' + n.categoryName + ')' : ''}`,
      color: colorForCategory(n.categoryName),
      shape: 'dot',
      size: Math.min(24, Math.max(14, 10 + Math.log2((n.wordCount || 10) + 1) * 2)),
      font: { size: 13, color: 'rgb(var(--surface-600))' },
    }))
    const edges = data.edges.map(e => ({
      from: e.from, to: e.to,
      color: { color: 'rgb(var(--surface-300))', highlight: 'rgb(var(--primary-400))' },
      width: 1,
      smooth: { type: 'continuous' },
    }))

    network = new Network(graphContainer.value, { nodes, edges }, {
      autoResize: true,
      physics: { enabled: true, barnesHut: { gravitationalConstant: -3000 } },
      interaction: { hover: true, tooltipDelay: 100 },
    })

    network.on('click', params => {
      if (params.nodes.length) {
        router.push(`/notes/${params.nodes[0]}`)
      }
    })
  } finally {
    loading.value = false
  }
}

onMounted(loadGraph)
onBeforeUnmount(() => { if (network) network.destroy() })
</script>
