import { ref } from 'vue'

const THEME_KEY = 'mk-theme'

const isDark = ref(false)

function applyTheme(dark) {
  isDark.value = dark
  document.documentElement.classList.toggle('dark', dark)
  localStorage.setItem(THEME_KEY, dark ? 'dark' : 'light')
}

function initTheme() {
  const saved = localStorage.getItem(THEME_KEY)
  if (saved === 'dark') { applyTheme(true); return }
  if (saved === 'light') { applyTheme(false); return }
  // 跟随系统
  const prefersDark = window.matchMedia?.('(prefers-color-scheme: dark)').matches
  applyTheme(!!prefersDark)
}

function toggleTheme() {
  applyTheme(!isDark.value)
}

export function useTheme() {
  return { isDark, initTheme, toggleTheme }
}
