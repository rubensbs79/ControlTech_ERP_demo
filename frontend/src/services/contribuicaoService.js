import api from './api'

export const contribuicaoService = {
  listar: async (filters = {}) => {
    const response = await api.get('/contribuicoes', { params: filters })
    return response.data
  },
  
  listarPendentes: async (empresaId = null) => {
    const params = empresaId ? { empresa_id: empresaId } : {}
    const response = await api.get('/contribuicoes/pendentes', { params })
    return response.data
  },
  
  listarMinhas: async () => {
    const response = await api.get('/contribuicoes/minhas')
    return response.data
  },

  /** Parcelas em aberto (mesmo cliente + campanha) para vincular à nova contribuição */
  listarContasReceberParaVinculo: async ({ campanha_evento_id, usuario_id = null }) => {
    const params = { campanha_evento_id }
    if (usuario_id != null && usuario_id !== '') params.usuario_id = usuario_id
    const response = await api.get('/contribuicoes/contas-receber-para-vinculo', { params })
    return response.data
  },
  
  baixarRecibo: async (contribuicaoId) => {
    const response = await api.get(`/contribuicoes/${contribuicaoId}/recibo`, {
      responseType: 'blob',
    })
    
    // Criar URL do blob e fazer download
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    
    // Extrair nome do arquivo do header Content-Disposition ou usar padrão
    const contentDisposition = response.headers['content-disposition']
    let filename = `recibo_contribuicao_${contribuicaoId}.pdf`
    if (contentDisposition) {
      const filenameMatch = contentDisposition.match(/filename="(.+)"/)
      if (filenameMatch) {
        filename = filenameMatch[1]
      }
    }
    
    link.setAttribute('download', filename)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  },
  
  buscar: async (id) => {
    const response = await api.get(`/contribuicoes/${id}`)
    return response.data
  },
  
  criar: async (formData) => {
    const response = await api.post('/contribuicoes', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },
  
  atualizar: async (id, data) => {
    const response = await api.put(`/contribuicoes/${id}`, data, {
      headers: {
        'Content-Type': 'application/json',
      },
    })
    return response.data
  },
  
  excluir: async (id) => {
    await api.delete(`/contribuicoes/${id}`)
  },
  
  /**
   * @param {object} payload - status, observacoes?, conta_receber_id?, criar_novo_titulo_contas_receber?,
   *   omitir_movimentacao_contas_receber?, recorrencia_ativa?, total_parcelas_titulo?, vencimentos_demais_parcelas? (ISO date[])
   */
  conciliar: async (id, payload) => {
    const response = await api.post(`/contribuicoes/${id}/conciliar`, payload)
    return response.data
  },
}



