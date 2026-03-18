import api from './api'

export const campanhaEventoService = {
  listar: async (statusFilter = null, empresaId = null, incluirPadrao = true) => {
    const params = {}
    if (statusFilter) params.status_filter = statusFilter
    if (empresaId) params.empresa_id = empresaId
    if (!incluirPadrao) params.incluir_padrao = false
    
    const response = await api.get('/campanhas-eventos', { params })
    return response.data
  },
  
  listarAtivas: async (empresaId = null) => {
    const params = {}
    if (empresaId) params.empresa_id = empresaId
    
    const response = await api.get('/campanhas-eventos/ativas', { params })
    return response.data
  },
  
  buscar: async (id) => {
    const response = await api.get(`/campanhas-eventos/${id}`)
    return response.data
  },
  
  criar: async (data) => {
    const response = await api.post('/campanhas-eventos', data)
    return response.data
  },
  
  atualizar: async (id, data) => {
    const response = await api.put(`/campanhas-eventos/${id}`, data)
    return response.data
  },
  
  encerrar: async (id) => {
    const response = await api.post(`/campanhas-eventos/${id}/encerrar`)
    return response.data
  },
  
  reativar: async (id) => {
    const response = await api.post(`/campanhas-eventos/${id}/reativar`)
    return response.data
  },
  
  definirPadrao: async (id) => {
    const response = await api.post(`/campanhas-eventos/${id}/definir-padrao`)
    return response.data
  },
  
  gerarLinkCurto: async (id) => {
    const response = await api.get(`/campanhas-eventos/${id}/link-curto`)
    return response.data
  },
}

