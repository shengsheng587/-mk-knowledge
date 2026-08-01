import api from './index'

export const categoriesApi = {
  list() {
    return api.get('/categories')
  },

  listFlat() {
    return api.get('/categories/flat')
  },

  create(data) {
    return api.post('/categories', data)
  },

  update(id, data) {
    return api.put(`/categories/${id}`, data)
  },

  delete(id) {
    return api.delete(`/categories/${id}`)
  },
}
