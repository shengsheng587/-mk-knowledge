import api from './index'

export const authApi = {
  status() { return api.get('/auth/status') },
  login(password) { return api.post('/auth/login', { password }) },
  logout() { return api.post('/auth/logout') },
  setup(password, enabled = true) { return api.post('/auth/setup', { password, enabled }) },
  disable() { return api.post('/auth/disable') },
}
