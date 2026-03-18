import api from './api'

export const logExclusaoService = {
  listar: async (filters = {}) => {
    const response = await api.get('/logs-exclusao', { params: filters })
    return response.data
  },
  
  buscar: async (id) => {
    const response = await api.get(`/logs-exclusao/${id}`)
    return response.data
  },
  
  restaurar: async (id) => {
    const response = await api.post(`/logs-exclusao/${id}/restaurar`)
    return response.data
  },
}

