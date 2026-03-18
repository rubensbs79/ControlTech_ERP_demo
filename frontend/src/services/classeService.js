import api from './api'

const classeService = {
  listar: async (empresaId = null) => {
    const params = empresaId ? { empresa_id: empresaId } : {}
    const response = await api.get('/classes', { params })
    return response.data
  },

  listarTodas: async () => {
    const response = await api.get('/classes/todos')
    return response.data
  },

  criar: async (classeData) => {
    const response = await api.post('/classes', classeData)
    return response.data
  },

  atualizar: async (id, classeData) => {
    const response = await api.put(`/classes/${id}`, classeData)
    return response.data
  },

  deletar: async (id) => {
    await api.delete(`/classes/${id}`)
  },
}

export default classeService




