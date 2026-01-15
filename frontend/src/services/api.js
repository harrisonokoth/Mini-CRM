import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
   timeout: 10000, // 10 second timeout
})

// Add request interceptor for debugging
api.interceptors.request.use((config) => {
  console.log(`🚀 API Request: ${config.method?.toUpperCase()} ${config.baseURL}${config.url}`)
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
}, (error) => {
  console.error('❌ Request interceptor error:', error)
  return Promise.reject(error)
})

// Added response interceptor for debugging
api.interceptors.response.use((response) => {
  console.log(`✅ API Response ${response.status}: ${response.config.url}`)
  return response
}, (error) => {
  console.error('❌ API Error:', {
    url: error.config?.url,
    method: error.config?.method,
    status: error.response?.status,
    statusText: error.response?.statusText,
    data: error.response?.data,
    message: error.message
  })
  
  // Handle network errors
  if (!error.response) {
    console.error('Network error or server not reachable')
    throw new Error('Network error. Please check if server is running.')
  }
  
  return Promise.reject(error)
})

export const authService = {
  async login(username, password) {
    console.log(`🔐 Login attempt for: ${username}`)
    try {
      const response = await api.post('/auth/login/', { username, password })
      console.log('✅ Login successful:', response.data)
      return response.data
    } catch (error) {
      console.error('❌ Login failed:', error)
      
      // Provide more specific error messages
      if (error.response) {
        // Server responded with error status
        if (error.response.status === 401) {
          throw new Error('Invalid username or password')
        } else if (error.response.status === 400) {
          throw new Error('Bad request. Please check your input.')
        } else if (error.response.status === 404) {
          throw new Error('Login endpoint not found. Check API URL.')
        } else if (error.response.status >= 500) {
          throw new Error('Server error. Please try again later.')
        }
      } else if (error.request) {
        // Request made but no response
        throw new Error('No response from server. Check if backend is running.')
      } else {
        // Something else happened
        throw new Error('Login failed: ' + error.message)
      }
      
      throw error // Re-throw the original error
    }
  },

  async logout() {
    try {
      await api.post('/auth/logout/')
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
  },

  // Helper method to check auth status
  isAuthenticated() {
    const token = localStorage.getItem('token')
    return !!token
  },

  // Get current user from localStorage
  getCurrentUser() {
    const userStr = localStorage.getItem('user')
    return userStr ? JSON.parse(userStr) : null
  }
}


export const crmService = {
  // Dashboard
  async getDashboardStats() {
    const response = await api.get('/dashboard/stats/')
    return response.data
  },

  // Companies
  async getCompanies() {
    const response = await api.get('/companies/')
    return response.data
  },
  async getCompany(id) {
    const response = await api.get(`/companies/${id}/`)
    return response.data
  },
  async createCompany(data) {
    const response = await api.post('/companies/', data)
    return response.data
  },
  async updateCompany(id, data) {
    const response = await api.put(`/companies/${id}/`, data)
    return response.data
  },
  async deleteCompany(id) {
    await api.delete(`/companies/${id}/`)
  },

  // Contacts
  async getContacts() {
    const response = await api.get('/contacts/')
    return response.data
  },
  async getContact(id) {
    const response = await api.get(`/contacts/${id}/`)
    return response.data
  },
  async createContact(data) {
    const response = await api.post('/contacts/', data)
    return response.data
  },
  async updateContact(id, data) {
    const response = await api.put(`/contacts/${id}/`, data)
    return response.data
  },
  async deleteContact(id) {
    await api.delete(`/contacts/${id}/`)
  },

  // Deals
  async getDeals() {
    const response = await api.get('/deals/')
    return response.data
  },
  async getDeal(id) {
    const response = await api.get(`/deals/${id}/`)
    return response.data
  },
  async createDeal(data) {
    const response = await api.post('/deals/', data)
    return response.data
  },
  async updateDeal(id, data) {
    const response = await api.put(`/deals/${id}/`, data)
    return response.data
  },
  async deleteDeal(id) {
    await api.delete(`/deals/${id}/`)
  },

  // Tasks
  async getTasks() {
    const response = await api.get('/tasks/')
    return response.data
  },
  async getTask(id) {
    const response = await api.get(`/tasks/${id}/`)
    return response.data
  },
  async createTask(data) {
    const response = await api.post('/tasks/', data)
    return response.data
  },
  async updateTask(id, data) {
    const response = await api.put(`/tasks/${id}/`, data)
    return response.data
  },
  async deleteTask(id) {
    await api.delete(`/tasks/${id}/`)
  },

  // Activities (NEW)
  async getActivities(params = {}) {
    const response = await api.get('/activities/', { params })
    return response.data
  },
  async getActivity(id) {
    const response = await api.get(`/activities/${id}/`)
    return response.data
  },
  async createActivity(data) {
    const response = await api.post('/activities/', data)
    return response.data
  },
  async updateActivity(id, data) {
    const response = await api.put(`/activities/${id}/`, data)
    return response.data
  },
  async deleteActivity(id) {
    await api.delete(`/activities/${id}/`)
  },
  async getActivityStats() {
    const response = await api.get('/activities/stats/')
    return response.data
  },
  async getRecentActivities() {
    const response = await api.get('/activities/recent/')
    return response.data
  },
  async getFollowupActivities() {
    const response = await api.get('/activities/followups/')
    return response.data
  },
  async markFollowupCompleted(id, notes = '') {
    const response = await api.post(`/activities/${id}/mark_followup_completed/`, { notes })
    return response.data
  },
  async getContactActivitySummary(contactId) {
    const response = await api.get(`/contacts/${contactId}/activity-summary/`)
    return response.data
  },
}

// Export individual services for convenience
export const ContactService = {
  getAll: crmService.getContacts,
  getById: crmService.getContact,
  create: crmService.createContact,
  update: crmService.updateContact,
  delete: crmService.deleteContact,
}

export const CompanyService = {
  getAll: crmService.getCompanies,
  getById: crmService.getCompany,
  create: crmService.createCompany,
  update: crmService.updateCompany,
  delete: crmService.deleteCompany,
}

export const DealService = {
  getAll: crmService.getDeals,
  getById: crmService.getDeal,
  create: crmService.createDeal,
  update: crmService.updateDeal,
  delete: crmService.deleteDeal,
}

export const TaskService = {
  getAll: crmService.getTasks,
  getById: crmService.getTask,
  create: crmService.createTask,
  update: crmService.updateTask,
  delete: crmService.deleteTask,
}

export const ActivityService = {
  getAll: crmService.getActivities,
  getById: crmService.getActivity,
  create: crmService.createActivity,
  update: crmService.updateActivity,
  delete: crmService.deleteActivity,
  getStats: crmService.getActivityStats,
  getRecent: crmService.getRecentActivities,
  getFollowups: crmService.getFollowupActivities,
  markFollowupCompleted: crmService.markFollowupCompleted,
  getContactActivitySummary: crmService.getContactActivitySummary,
  getActivityTypes() {
    return [
      { value: 'call', text: 'Phone Call', icon: 'mdi-phone', color: 'blue' },
      { value: 'email', text: 'Email', icon: 'mdi-email', color: 'green' },
      { value: 'meeting', text: 'Meeting', icon: 'mdi-calendar', color: 'orange' },
      { value: 'note', text: 'Internal Note', icon: 'mdi-note', color: 'grey' },
      { value: 'task_created', text: 'Task Created', icon: 'mdi-checkbox-marked-circle-plus', color: 'purple' },
      { value: 'task_completed', text: 'Task Completed', icon: 'mdi-check-circle', color: 'teal' },
      { value: 'deal_created', text: 'Deal Created', icon: 'mdi-handshake', color: 'indigo' },
      { value: 'deal_updated', text: 'Deal Updated', icon: 'mdi-update', color: 'deep-orange' },
      { value: 'other', text: 'Other', icon: 'mdi-dots-horizontal', color: 'brown' },
    ]
  },
  getDirectionOptions() {
    return [
      { value: 'incoming', text: 'Incoming' },
      { value: 'outgoing', text: 'Outgoing' },
    ]
  }
}

export default api
