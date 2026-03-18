import api from './api'

export const permissaoService = {
  listar: async (tipoUsuarioId = null, recursoId = null) => {
    const params = {}
    if (tipoUsuarioId) params.tipo_usuario_id = tipoUsuarioId
    if (recursoId) params.recurso_id = recursoId
    const response = await api.get('/permissoes', { params })
    return response.data
  },
  
  buscar: async (id) => {
    const response = await api.get(`/permissoes/${id}`)
    return response.data
  },
  
  criar: async (data) => {
    const response = await api.post('/permissoes', data)
    return response.data
  },
  
  atualizar: async (id, data) => {
    const response = await api.put(`/permissoes/${id}`, data)
    return response.data
  },
  
  excluir: async (id) => {
    await api.delete(`/permissoes/${id}`)
  },
  
  criarBulk: async (tipoUsuarioId, recursoIds, permissoes) => {
    const response = await api.post('/permissoes/bulk', {
      tipo_usuario_id: tipoUsuarioId,
      recurso_ids: recursoIds,
      ...permissoes
    })
    return response.data
  },
}






