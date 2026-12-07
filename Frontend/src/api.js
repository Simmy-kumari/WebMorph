import axios from 'axios'

export const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export const api = axios.create({
  baseURL: API_URL,
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('webmorph_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export async function getHealth() {
  const { data } = await api.get('/api/health')
  return data
}

export async function authRegister(payload) {
  const { data } = await api.post('/auth/register', payload)
  return data
}

export async function authLogin(payload) {
  const { data } = await api.post('/auth/login', payload)
  return data
}

export async function authSendOtp(email) {
  const { data } = await api.post('/auth/send-otp', { email })
  return data
}

export async function authVerifyOtp(email, code) {
  const { data } = await api.post('/auth/verify-otp', { email, code })
  return data
}

export async function authLogout() {
  const { data } = await api.post('/auth/logout')
  return data
}

export async function getProfile() {
  const { data } = await api.get('/api/profile')
  return data
}

export async function analyzeIntent(prompt, context = {}) {
  const { data } = await api.post('/api/intent/analyze', { prompt, context })
  return data
}

export async function executeIntent(prompt, context = {}) {
  const { data } = await api.post('/api/intent/execute', { prompt, context })
  return data
}

export async function fetchHistory() {
  const { data } = await api.get('/api/history')
  return data
}

export async function searchProducts(params) {
  const { data } = await api.get('/api/products/search', { params })
  return data
}

export async function compareProductsApi(productIds) {
  const { data } = await api.post('/api/products/compare', { product_ids: productIds })
  return data
}

export async function recommendProductsApi(payload) {
  const { data } = await api.post('/api/products/recommend', payload)
  return data
}

export async function fetchSalesAnalytics(params = {}) {
  const { data } = await api.get('/api/sales/analytics', { params })
  return data
}

export async function uploadSalesFile(file) {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await api.post('/api/sales/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function resetSalesSample() {
  const { data } = await api.post('/api/sales/reset-sample')
  return data
}

export async function exportSalesReport(format = 'excel', params = {}) {
  const response = await api.get('/api/sales/export', {
    params: { format, ...params },
    responseType: 'blob',
  })
  const ext = format === 'pdf' ? 'pdf' : 'xlsx'
  const url = window.URL.createObjectURL(new Blob([response.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', `webmorph_sales_report.${ext}`)
  document.body.appendChild(link)
  link.click()
  link.remove()
  window.URL.revokeObjectURL(url)
}

export async function fetchLearningTrack(topic = 'python') {
  const { data } = await api.get('/api/guidance/learning', { params: { topic } })
  return data
}

export async function fetchCareerProfile(roleId = 'fullstack') {
  const { data } = await api.get('/api/guidance/career', { params: { role_id: roleId } })
  return data
}

export async function analyzeSkillGapApi(roleId, currentSkills) {
  const { data } = await api.post('/api/guidance/career/skill-gap', {
    role_id: roleId,
    current_skills: currentSkills,
  })
  return data
}

export async function uploadResumeFile(file, jobDescription) {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('job_description', jobDescription || '')
  const { data } = await api.post('/api/resume/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function analyzeResumeTextApi(resumeText, jobDescription) {
  const { data } = await api.post('/api/resume/analyze-text', {
    resume_text: resumeText,
    job_description: jobDescription,
  })
  return data
}

export async function exportOptimizedResume(format = 'pdf') {
  const response = await api.get('/api/resume/export', {
    params: { format },
    responseType: 'blob',
  })
  const ext = format === 'docx' ? 'docx' : 'pdf'
  const url = window.URL.createObjectURL(new Blob([response.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', `webmorph_ats_resume.${ext}`)
  document.body.appendChild(link)
  link.click()
  link.remove()
  window.URL.revokeObjectURL(url)
}

export async function submitFeedbackApi(payload) {
  const { data } = await api.post('/api/feedback', payload)
  return data
}

export async function fetchFeedbackApi() {
  const { data } = await api.get('/api/feedback')
  return data
}

export async function fetchPreferencesApi() {
  const { data } = await api.get('/api/preferences')
  return data
}

export async function updatePreferencesApi(payload) {
  const { data } = await api.put('/api/preferences', payload)
  return data
}

export async function deleteHistoryItemApi(historyId) {
  const { data } = await api.delete(`/api/history/${historyId}`)
  return data
}

export async function clearAllHistoryApi() {
  const { data } = await api.delete('/api/history')
  return data
}

export async function uploadProfilePhotoApi(file) {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await api.post('/api/profile/photo', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function fetchProfilePhotoBlobUrl() {
  const response = await api.get('/api/profile/photo', { responseType: 'blob' })
  return window.URL.createObjectURL(response.data)
}

export async function deleteProfilePhotoApi() {
  const { data } = await api.delete('/api/profile/photo')
  return data
}

export async function uploadAttachmentApi(file) {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await api.post('/api/uploads', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function confirmResumeSkillApi(skill, confirm, remove = false) {
  const { data } = await api.post('/api/resume/confirm-skill', { skill, confirm, remove })
  return data
}
