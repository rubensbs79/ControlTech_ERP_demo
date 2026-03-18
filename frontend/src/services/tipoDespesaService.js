import api from './api'

export const tipoDespesaService = {
  listar: async () => {
    const response = await api.get('/tipos-despesa')
    return response.data
  },
  
  listarTodos: async () => {
    const response = await api.get('/tipos-despesa/todos')
    return response.data
  },
  
  criar: async (data) => {
    const response = await api.post('/tipos-despesa', data)
    return response.data
  },
  
  atualizar: async (id, data) => {
    const response = await api.put(`/tipos-despesa/${id}`, data)
    return response.data
  },
  
  excluir: async (id) => {
    await api.delete(`/tipos-despesa/${id}`)
  },
}






