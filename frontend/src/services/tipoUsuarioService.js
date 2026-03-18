import api from './api'

export const tipoUsuarioService = {
  listar: async () => {
    const response = await api.get('/tipos-usuario')
    return response.data
  },
  
  buscar: async (id) => {
    const response = await api.get(`/tipos-usuario/${id}`)
    return response.data
  },
  
  criar: async (data) => {
    const response = await api.post('/tipos-usuario', data)
    return response.data
  },
  
  atualizar: async (id, data) => {
    const response = await api.put(`/tipos-usuario/${id}`, data)
    return response.data
  },
  
  excluir: async (id) => {
    await api.delete(`/tipos-usuario/${id}`)
  },
}






