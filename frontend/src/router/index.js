import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('../views/LoginView.vue'),
  },
  {
    path: '/',
    name: 'home',
    component: () => import('../views/HomeView.vue'),
  },
  {
    path: '/notes',
    name: 'notes',
    component: () => import('../views/NoteListView.vue'),
  },
  {
    path: '/notes/new',
    name: 'note-new',
    component: () => import('../views/NoteEditorView.vue'),
  },
  {
    path: '/notes/:id',
    name: 'note-view',
    component: () => import('../views/NoteView.vue'),
  },
  {
    path: '/notes/:id/edit',
    name: 'note-edit',
    component: () => import('../views/NoteEditorView.vue'),
  },
  {
    path: '/category/:slug',
    name: 'category',
    component: () => import('../views/NoteListView.vue'),
  },
  {
    path: '/search',
    name: 'search',
    component: () => import('../views/SearchView.vue'),
  },
  {
    path: '/graph',
    name: 'graph',
    component: () => import('../views/GraphView.vue'),
  },
  {
    path: '/ai',
    name: 'ai-assistant',
    component: () => import('../views/AIAssistantView.vue'),
  },
  {
    path: '/settings',
    name: 'settings',
    component: () => import('../views/SettingsView.vue'),
  },
  {
    path: '/import',
    name: 'import',
    component: () => import('../views/ImportView.vue'),
  },
  {
    path: '/flashcards',
    name: 'flashcards',
    component: () => import('../views/FlashcardsView.vue'),
  },
  {
    path: '/mistakes',
    name: 'mistakes',
    component: () => import('../views/MistakesView.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

export default router
