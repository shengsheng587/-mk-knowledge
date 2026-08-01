import api from './index'

// 慢操作接口统一使用更长超时（OCR 模型加载、网页抓取、PDF 解析、导入导出等）
const SLOW_TIMEOUT = 180000
const VERY_SLOW_TIMEOUT = 300000

// 模板系统
export const templatesApi = {
  list() { return api.get('/templates') },
  create(data) { return api.post('/templates', data) },
  delete(name) { return api.delete(`/templates/${name}`) },
}

// 网页剪藏
export const clipperApi = {
  clip(url) { return api.post('/clipper', { url }, { timeout: SLOW_TIMEOUT }) },
}

// PDF 解析
export const pdfApi = {
  parse(file) {
    const data = new FormData()
    data.append('file', file)
    return api.post('/parse/pdf', data, { timeout: SLOW_TIMEOUT })
  },
}

// 闪卡
export const cardsApi = {
  list(params) { return api.get('/cards', { params }) },
  due() { return api.get('/cards/due') },
  stats() { return api.get('/cards/stats') },
  create(data) { return api.post('/cards', data) },
  extract(noteId) { return api.post('/cards/extract', null, { params: { note_id: noteId } }) },
  review(id, quality) { return api.post(`/cards/${id}/review`, { quality }) },
  delete(id) { return api.delete(`/cards/${id}`) },
}

// 错题
export const mistakesApi = {
  list(subject) { return api.get('/mistakes', { params: { subject } }) },
  subjects() { return api.get('/mistakes/subjects') },
  stats() { return api.get('/mistakes/stats') },
  get(id) { return api.get(`/mistakes/${id}`) },
  create(data) { return api.post('/mistakes', data) },
  update(id, data) { return api.put(`/mistakes/${id}`, data) },
  delete(id) { return api.delete(`/mistakes/${id}`) },
}

// 导出 / 导入
export const exportApi = {
  exportAll() {
    return api.post('/export', null, { responseType: 'blob', timeout: VERY_SLOW_TIMEOUT })
  },
  importZip(file) {
    const data = new FormData()
    data.append('file', file)
    return api.post('/import', data, { timeout: VERY_SLOW_TIMEOUT })
  },
}

// OCR
export const ocrApi = {
  status() { return api.get('/ocr/status') },
  recognize(file) {
    const data = new FormData()
    data.append('file', file)
    return api.post('/ocr', data, { timeout: VERY_SLOW_TIMEOUT })
  },
}
