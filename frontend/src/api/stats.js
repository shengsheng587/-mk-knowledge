import api from './index'

export const statsApi = {
  get() {
    return api.get('/stats')
  },
}
