import api from './api'

export const relatorioAniversariantesService = {
  obter: async (params) => {
    const response = await api.get('/relatorios/aniversariantes', { params })
    return response.data
  },

  exportarCSV: async (params) => {
    const response = await api.get('/relatorios/aniversariantes/exportar/csv', {
      params,
      responseType: 'blob'
    })
    return response.data
  },

  exportarPDF: async (params) => {
    const response = await api.get('/relatorios/aniversariantes/exportar/pdf', {
      params,
      responseType: 'blob'
    })
    return response.data
  }
}



