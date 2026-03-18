import api from './api'

export const despesaService = {
  listar: async (filters = {}) => {
    const response = await api.get('/despesas', { params: filters })
    return response.data
  },
  
  buscar: async (id) => {
    const response = await api.get(`/despesas/${id}`)
    return response.data
  },
  
  criar: async (formData) => {
    const response = await api.post('/despesas', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },
  
  atualizar: async (id, data) => {
    // Se data é FormData, usar multipart/form-data, senão application/json
    const headers = data instanceof FormData 
      ? { 'Content-Type': 'multipart/form-data' }
      : {}
    const response = await api.put(`/despesas/${id}`, data, { headers })
    return response.data
  },
  
  excluir: async (id) => {
    await api.delete(`/despesas/${id}`)
  },
}






