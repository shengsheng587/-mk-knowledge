<template>
  <div class="page-container">
    <!-- 顶部 -->
    <div class="flex items-center justify-between mb-5">
      <div>
        <h1 class="text-xl font-bold text-surface-900">闪卡复习</h1>
        <p class="text-xs text-surface-400 mt-0.5">今日待复习 {{ stats.due }} 张 · 共 {{ stats.total }} 张</p>
      </div>
    </div>

    <div class="grid grid-cols-3 gap-4">
      <!-- 左：复习区 -->
      <div class="col-span-2">
        <!-- 有卡片待复习 -->
        <div v-if="dueCards.length" class="card p-6">
          <div class="flex items-center justify-between mb-4">
            <span class="text-xs text-surface-400">第 {{ currentIndex + 1 }} / {{ dueCards.length }} 张</span>
            <span v-if="currentCard?.noteTitle" class="text-xs text-surface-400">来自：{{ currentCard.noteTitle }}</span>
          </div>

          <!-- 卡片 -->
          <div @click="flipped = !flipped" class="min-h-[220px] cursor-pointer flex flex-col items-center justify-center text-center select-none rounded-xl border-2 border-dashed transition-all"
            :class="flipped ? 'border-primary-300 bg-primary-50/50' : 'border-surface-200'">
            <div v-if="!flipped" class="px-8 py-6">
              <span class="text-[10px] text-surface-400 uppercase tracking-widest mb-3 block">问题</span>
              <p class="text-lg font-medium text-surface-900 leading-relaxed">{{ currentCard.front }}</p>
              <p class="text-xs text-surface-300 mt-4">点击显示答案</p>
            </div>
            <div v-else class="px-8 py-6">
              <span class="text-[10px] text-primary-400 uppercase tracking-widest mb-3 block">答案</span>
              <p class="text-base text-surface-700 leading-relaxed whitespace-pre-wrap">{{ currentCard.back }}</p>
            </div>
          </div>

          <!-- 打分按钮 -->
          <transition name="fade">
            <div v-if="flipped" class="flex items-center justify-center gap-3 mt-6">
              <button @click="rate(0)" class="px-4 py-2 rounded-lg bg-red-50 text-red-600 text-sm font-medium hover:bg-red-100 transition-colors">忘记</button>
              <button @click="rate(2)" class="px-4 py-2 rounded-lg bg-amber-50 text-amber-600 text-sm font-medium hover:bg-amber-100 transition-colors">困难</button>
              <button @click="rate(4)" class="px-4 py-2 rounded-lg bg-emerald-50 text-emerald-600 text-sm font-medium hover:bg-emerald-100 transition-colors">良好</button>
              <button @click="rate(5)" class="px-4 py-2 rounded-lg bg-primary-50 text-primary-600 text-sm font-medium hover:bg-primary-100 transition-colors">完美</button>
            </div>
          </transition>
        </div>

        <!-- 今日完成 -->
        <div v-else class="card p-10 text-center">
          <div class="text-5xl mb-4">🎉</div>
          <h3 class="text-base font-semibold text-surface-800 mb-1">今日复习完毕！</h3>
          <p class="text-sm text-surface-400 mb-6">共 {{ stats.total }} 张卡片，明天再来看看新卡片</p>
          <div class="inline-flex items-center gap-2 text-xs text-surface-500 bg-surface-50 rounded-full px-4 py-2">
            <span class="w-2 h-2 bg-emerald-400 rounded-full"></span>
            <span>间隔重复记忆，越复习越牢固</span>
          </div>
        </div>
      </div>

      <!-- 右：卡片列表 -->
      <div class="card p-4 max-h-[520px] flex flex-col">
        <div class="flex items-center justify-between mb-3">
          <h2 class="text-xs font-semibold text-surface-500 uppercase tracking-wider">全部卡片</h2>
          <span class="text-[11px] text-surface-400">{{ allCards.length }} 张</span>
        </div>
        <div class="flex-1 overflow-y-auto space-y-1 pr-1">
          <div v-if="allCards.length === 0" class="text-center py-8 text-surface-300 text-xs">
            <p>还没有闪卡</p>
            <p class="mt-1 text-[11px]">在笔记中用 Q:: 问题 A:: 答案<br/>可自动提取</p>
          </div>
          <div v-for="card in allCards" :key="card.id"
            class="px-3 py-2 rounded-lg hover:bg-surface-50 transition-colors flex items-center gap-2 group">
            <span class="w-1.5 h-1.5 rounded-full flex-shrink-0"
              :class="card.dueDate <= today ? 'bg-primary-400' : 'bg-surface-200'"></span>
            <div class="flex-1 min-w-0">
              <p class="text-xs text-surface-700 truncate">{{ card.front }}</p>
              <p class="text-[10px] text-surface-400">{{ card.dueDate }} 复习</p>
            </div>
            <button @click="removeCard(card.id)" class="opacity-0 group-hover:opacity-100 text-surface-300 hover:text-red-500 transition-all">
              <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { cardsApi } from '../api/learning'

const dueCards = ref([])
const allCards = ref([])
const stats = ref({ total: 0, due: 0 })
const currentIndex = ref(0)
const flipped = ref(false)
const today = new Date().toISOString().slice(0, 10)

const currentCard = computed(() => dueCards.value[currentIndex.value])

async function loadAll() {
  try {
    const [dueData, listData, statsData] = await Promise.all([
      cardsApi.due(),
      cardsApi.list(),
      cardsApi.stats(),
    ])
    dueCards.value = dueData.cards || []
    allCards.value = listData.cards || []
    stats.value = statsData
    currentIndex.value = 0
    flipped.value = false
  } catch (e) {
    console.error(e)
  }
}

async function rate(quality) {
  const card = currentCard.value
  if (!card) return
  try {
    await cardsApi.review(card.id, quality)
    dueCards.value.splice(currentIndex.value, 1)
    if (currentIndex.value >= dueCards.value.length) currentIndex.value = 0
    flipped.value = false
    loadAll()
  } catch (e) {
    console.error(e)
  }
}

async function removeCard(id) {
  await cardsApi.delete(id)
  loadAll()
}

onMounted(loadAll)
</script>
