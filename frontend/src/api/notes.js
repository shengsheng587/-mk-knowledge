import api from './index'

export const notesApi = {
  list(params = {}) {
    return api.get('/notes', { params })
  },

  getRecent(limit = 5) {
    return api.get('/notes/recent', { params: { limit } })
  },

  getPinned() {
    return api.get('/notes/pinned')
  },

  get(id) {
    return api.get(`/notes/${id}`)
  },

  // 创建笔记 — 不手动设 Content-Type，axios 自动处理 FormData 的 boundary
  create(data) {
    return api.post('/notes', data)
  },

  // 更新笔记
  update(id, data) {
    return api.put(`/notes/${id}`, data)
  },

  delete(id) {
    return api.delete(`/notes/${id}`)
  },

  move(id, data) {
    return api.put(`/notes/${id}/move`, data)
  },

  togglePin(id) {
    return api.post(`/notes/${id}/pin`)
  },

  listVersions(id) {
    return api.get(`/notes/${id}/versions`)
  },

  getVersion(versionId) {
    return api.get(`/versions/${versionId}`)
  },

  restoreVersion(versionId) {
    return api.post(`/versions/${versionId}/restore`)
  },
}
