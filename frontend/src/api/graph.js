import api from './index'

export const graphApi = {
  get() {
    return api.get('/graph')
  },

  getNeighborhood(noteId) {
    return api.get(`/graph/note/${noteId}`)
  },
}
