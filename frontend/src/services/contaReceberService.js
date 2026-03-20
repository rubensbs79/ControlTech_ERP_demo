import api from './api'

export const contaReceberService = {
  listar: async (filters = {}) => {
    const response = await api.get('/contas-receber', { params: filters })
    return response.data
  },

  criarParcelado: async (payload) => {
    const response = await api.post('/contas-receber', payload)
    return response.data
  },

  registrarRecebimento: async (contaId, payload, empresaId = null) => {
    const params = {}
    if (empresaId != null && empresaId !== '') params.empresa_id = empresaId
    const response = await api.post(`/contas-receber/${contaId}/recebimentos`, payload, { params })
    return response.data
  },

  simularRenegociacaoGrupo: async (grupoId, payload, empresaId = null) => {
    const params = {}
    if (empresaId != null && empresaId !== '') params.empresa_id = empresaId
    const response = await api.post(
      `/contas-receber/grupo/${grupoId}/simular-renegociacao`,
      payload,
      { params }
    )
    return response.data
  },

  renegociarGrupo: async (grupoId, payload, empresaId = null) => {
    const params = {}
    if (empresaId != null && empresaId !== '') params.empresa_id = empresaId
    const response = await api.post(`/contas-receber/grupo/${grupoId}/renegociar`, payload, { params })
    return response.data
  },
}
