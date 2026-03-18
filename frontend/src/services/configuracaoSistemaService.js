import api from './api'

export const configuracaoSistemaService = {
  obter: async () => {
    const response = await api.get('/configuracao-sistema')
    return response.data
  },

  atualizar: async (data) => {
    const response = await api.put('/configuracao-sistema', data)
    return response.data
  },

  uploadLogoLogin: async (file) => {
    const formData = new FormData()
    formData.append('logomarca', file)
    const response = await api.post('/configuracao-sistema/upload-logo-login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },
}



