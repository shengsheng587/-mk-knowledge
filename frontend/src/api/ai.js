import api from './index'

// AI 接口需要更长超时（大模型生成较慢，可能 60-120 秒）
const AI_TIMEOUT = 120000

export const aiApi = {
  // 获取配置状态
  getConfig() {
    return api.get('/ai/config', { timeout: AI_TIMEOUT })
  },

  // 保存配置
  saveConfig(data) {
    return api.post('/ai/config', data, { timeout: AI_TIMEOUT })
  },

  // RAG 问答
  query(question, maxNotes) {
    return api.post('/ai/query', { question, max_notes: maxNotes }, { timeout: AI_TIMEOUT })
  },

  // AI 摘要
  summarize(noteId) {
    return api.post('/ai/summarize', { note_id: noteId }, { timeout: AI_TIMEOUT })
  },

  // AI 翻译
  translate(text, targetLang = '中文') {
    return api.post('/ai/translate', { text, target_lang: targetLang }, { timeout: AI_TIMEOUT })
  },

  // AI 自测
  quiz(noteId, questionType = 'choice') {
    return api.post('/ai/quiz', { note_id: noteId, question_type: questionType }, { timeout: AI_TIMEOUT })
  },
}
