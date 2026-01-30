import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000
})

export const chatAPI = {
  sendMessage: async (query) => {
    const response = await api.post('/chat', { query })
    return response.data
  }
}

export const deliveryAPI = {
  checkRange: async (address, travelMode) => {
    const response = await api.post('/delivery', { address, travel_mode: travelMode })
    return response.data
  }
}

export const menuAPI = {
  getMenuList: async () => {
    const response = await api.get('/menu/list')
    return response.data
  },
  searchMenu: async (params) => {
    const response = await api.post('/menu/search', params)
    return response.data
  },
  syncVectors: async () => {
    const response = await api.post('/menu/sync-vectors')
    return response.data
  }
}

export const ragAPI = {
  query: async (query) => {
    const response = await api.post('/rag/query', { query })
    return response.data
  }
}

export default api
