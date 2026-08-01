import api from './index'

export const searchApi = {
  search(params) {
    return api.get('/search', { params })
  },

  suggestions(q) {
    return api.get('/search/suggestions', { params: { q } })
  },

  tags(q = '') {
    return api.get('/search/tags', { params: { q } })
  },
}
