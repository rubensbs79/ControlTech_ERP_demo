import apiPublic from './apiPublic'

export const contribuicaoPublicaService = {
  obterDadosCampanha: async (slug, token) => {
    const response = await apiPublic.get(`/publico/dados/${slug}/${token}`)
    return response.data
  },
  
  buscarUsuarioPorEmail: async (slug, token, email) => {
    try {
      const response = await apiPublic.get(`/publico/buscar-usuario/${slug}/${token}`, {
        params: { email }
      })
      return response.data
    } catch (error) {
      if (error.response?.status === 404) {
        return null // Usuário não encontrado
      }
      throw error
    }
  },
  
  enviarContribuicao: async (slug, token, dados) => {
    const formData = new FormData()
    
    // Adicionar campos de texto
    Object.keys(dados).forEach(key => {
      if (key !== 'comprovante' && dados[key] !== null && dados[key] !== undefined) {
        if (dados[key] instanceof Date) {
          formData.append(key, dados[key].toISOString().split('T')[0])
        } else {
          formData.append(key, dados[key])
        }
      }
    })
    
    // Adicionar arquivo de comprovante se existir
    if (dados.comprovante && dados.comprovante instanceof File) {
      formData.append('comprovante', dados.comprovante)
    }
    
    const response = await apiPublic.post(`/publico/contribuir/${slug}/${token}`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },
}

