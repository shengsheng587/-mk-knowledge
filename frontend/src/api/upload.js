import api from './index'

export const uploadApi = {
  // 上传单个文件
  upload(file) {
    const data = new FormData()
    data.append('file', file)
    return api.post('/upload', data)
  },

  // 批量上传
  uploadMultiple(files) {
    const data = new FormData()
    files.forEach(f => data.append('files', f))
    return api.post('/upload/multiple', data)
  },

  // 删除上传的文件
  delete(path) {
    return api.delete('/upload', { params: { path } })
  },
}
