import api from './api'

export const recursoService = {
  listar: async () => {
    const response = await api.get('/recursos')
    return response.data
  },
  
  buscar: async (id) => {
    const response = await api.get(`/recursos/${id}`)
    return response.data
  },
  
  criar: async (data) => {
    const response = await api.post('/recursos', data)
    return response.data
  },
  
  atualizar: async (id, data) => {
    const response = await api.put(`/recursos/${id}`, data)
    return response.data
  },
  
  excluir: async (id) => {
    await api.delete(`/recursos/${id}`)
  },
}






