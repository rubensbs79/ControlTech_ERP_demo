import api from './api'

export const categoriaService = {
  listar: async () => {
    const response = await api.get('/categorias')
    return response.data
  },
  
  listarTodos: async () => {
    const response = await api.get('/categorias/todos')
    return response.data
  },
  
  criar: async (data) => {
    const response = await api.post('/categorias', data)
    return response.data
  },
  
  atualizar: async (id, data) => {
    const response = await api.put(`/categorias/${id}`, data)
    return response.data
  },
  
  excluir: async (id) => {
    await api.delete(`/categorias/${id}`)
  },
}

