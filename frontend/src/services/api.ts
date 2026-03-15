import axios from 'axios'

const api = axios.create({ baseURL: '/api/v1' })
api.interceptors.request.use(c => { const t = localStorage.getItem('elb_token'); if (t) c.headers.Authorization = `Bearer ${t}`; return c })

export const authApi = {
  login:    (username: string, password: string) => api.post('/auth/login', { username, password }),
  register: (d: any) => api.post('/auth/register', d),
  me:       () => api.get('/auth/me'),
}

export const queryApi = {
  createSession: (department_id?: string) => api.post('/query/session', { department_id }),
  send:          (query: string, session_id?: string, department_code?: string) => api.post('/query', { query, session_id, department_code }),
  clarify:       (session_id: string, query_id: string, clarification: string) => api.post('/query/clarify', { session_id, query_id, clarification }),
}

export const adminApi = {
  getDepts:      () => api.get('/admin/departments'),
  createDept:    (d: any) => api.post('/admin/departments', d),
  updateDept:    (id: string, d: any) => api.put(`/admin/departments/${id}`, d),
  deleteDept:    (id: string) => api.delete(`/admin/departments/${id}`),
  getVocab:      (dept_id?: string) => api.get('/admin/vocabulary', { params: dept_id ? { department_id: dept_id } : {} }),
  createVocab:   (d: any) => api.post('/admin/vocabulary', d),
  deleteVocab:   (id: string) => api.delete(`/admin/vocabulary/${id}`),
  getPatterns:   () => api.get('/admin/patterns'),
  approvePattern:(id: string, d: any) => api.post(`/admin/patterns/${id}/approve`, d),
}

export const analyticsApi = {
  overview: () => api.get('/analytics/overview'),
  recent:   (limit = 20) => api.get('/analytics/queries/recent', { params: { limit } }),
}

export default api
