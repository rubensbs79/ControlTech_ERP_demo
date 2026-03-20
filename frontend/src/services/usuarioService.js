import api from './api'

export const usuarioService = {
  listar: async (skip = 0, limit = 100, q = null, empresa_id = null) => {
    const params = { skip, limit }
    if (q) params.q = q
    if (empresa_id !== null) params.empresa_id = empresa_id
    const response = await api.get('/usuarios', { params })
    return response.data
  },
  
  buscar: async (id) => {
    const response = await api.get(`/usuarios/${id}`)
    return response.data
  },
  
  criar: async (data, empresa_id = null) => {
    const params = {}
    if (empresa_id != null && empresa_id !== '') params.empresa_id = empresa_id
    const response = await api.post('/usuarios', data, { params })
    return response.data
  },
  
  atualizar: async (id, data) => {
    const response = await api.put(`/usuarios/${id}`, data)
    return response.data
  },
  
  desativar: async (id) => {
    await api.delete(`/usuarios/${id}`)
  },
  
  buscarPorTermo: async (termo) => {
    const response = await api.get('/usuarios/search', { params: { q: termo } })
    return response.data
  },
  
  obterPerfil: async () => {
    const response = await api.get('/usuarios/perfil/me')
    return response.data
  },
  
  atualizarPerfil: async (data) => {
    const response = await api.put('/usuarios/perfil/me', data)
    return response.data
  },
  
  alterarSenha: async (senhaAtual, senhaNova) => {
    await api.put('/usuarios/senha/alterar', {
      senha_atual: senhaAtual,
      senha_nova: senhaNova,
    })
  },
  
  listarPendentes: async () => {
    const response = await api.get('/usuarios/pendentes')
    return response.data
  },
  
  aprovar: async (id) => {
    const response = await api.post(`/usuarios/${id}/aprovar`)
    return response.data
  },
  
  negar: async (id) => {
    await api.post(`/usuarios/${id}/negar`)
  },
  
  enviarResetSenha: async (usuarioId) => {
    const response = await api.post(`/usuarios/${usuarioId}/enviar-reset-senha`)
    return response.data
  },
  
  enviarConviteCadastro: async (email) => {
    const response = await api.post('/usuarios/enviar-convite-cadastro', null, {
      params: { email }
    })
    return response.data
  },
  
  ativar: async (id) => {
    const response = await api.post(`/usuarios/${id}/ativar`)
    return response.data
  },
  
  excluir: async (id, motivo = null) => {
    const params = {}
    if (motivo) params.motivo = motivo
    await api.delete(`/usuarios/${id}/excluir`, { params })
  },
}

