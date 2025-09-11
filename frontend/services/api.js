import axios from 'axios'
import Cookies from 'js-cookie'

const baseURL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
const api = axios.create({
  baseURL: `${baseURL}/api`,
})

api.interceptors.request.use((config) => {
  const token = Cookies.get('auth_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const apiClient = {
  // Auth
  async login(email, password) {
    // В MVP логинимся как админ через form-encoded OAuth2 password flow
    const form = new URLSearchParams()
    form.append('username', email)
    form.append('password', password)
    const { data } = await api.post('/auth/token', form, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    })
    return data
  },

  // Users
  async getUsers() {
    const { data } = await api.get('/users')
    return data
  },

  // Projects
  async getProjects() {
    const { data } = await api.get('/projects')
    return data
  },
  async updateTaskStatus(projectId, taskId, newStatus) {
    const { data } = await api.put(`/projects/${projectId}/tasks/${taskId}`, { status: newStatus })
    return data
  },

  // Optional: AI Review одной кнопкой
  async analyzeProject(projectId) {
    const { data } = await api.post(`/ai/review/${projectId}`)
    return data
  },
}
