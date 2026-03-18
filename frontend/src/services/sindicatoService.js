import api from './api'

export const sindicatoService = {
  obter: async (empresaId = null) => {
    const params = empresaId ? { empresa_id: empresaId } : {}
    const response = await api.get('/sindicato', { params })
    return response.data
  },
  
  criar: async (data) => {
    const response = await api.post('/sindicato', data)
    return response.data
  },
  
  listar: async () => {
    const response = await api.get('/sindicato/listar')
    return response.data
  },
  
  listarPublico: async () => {
    const response = await api.get('/sindicato/publico')
    return response.data
  },
  
  atualizar: async (data, empresaId = null) => {
    const params = empresaId ? { empresa_id: empresaId } : {}
    const response = await api.put('/sindicato', data, { params })
    return response.data
  },
  
  atualizarValorSugerido: async (valor, empresaId = null) => {
    const params = { valor }
    if (empresaId) params.empresa_id = empresaId
    const response = await api.put('/sindicato/valor-sugerido', null, { params })
    return response.data
  },
  
  obterValorSugerido: async () => {
    const response = await api.get('/valor-sugerido')
    return response.data
  },
  
  uploadLogomarca: async (file, empresaId = null) => {
    const formData = new FormData()
    formData.append('logomarca', file)
    const params = empresaId ? { empresa_id: empresaId } : {}
    const response = await api.post('/sindicato/upload-logo', formData, {
      params,
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },
  
  uploadLogomarcaSidebar: async (file, empresaId = null) => {
    const formData = new FormData()
    formData.append('logomarca', file)
    const params = empresaId ? { empresa_id: empresaId } : {}
    const response = await api.post('/sindicato/upload-logo-sidebar', formData, {
      params,
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },
}

