import api from './api'

export const dashboardService = {
  obterMetricas: async (dataInicio = null, dataFim = null, classeIds = null, empresaId = null, campanhaEventoId = null) => {
    const params = new URLSearchParams()
    if (dataInicio) params.append('data_inicio', dataInicio)
    if (dataFim) params.append('data_fim', dataFim)
    if (empresaId) params.append('empresa_id', empresaId.toString())
    if (campanhaEventoId) params.append('campanha_evento_id', campanhaEventoId.toString())
    if (classeIds && Array.isArray(classeIds) && classeIds.length > 0) {
      classeIds.forEach(id => {
        params.append('classe_ids', id.toString())
      })
    }
    const response = await api.get(`/dashboard/metricas?${params.toString()}`)
    return response.data
  },
  
  obterGraficoMensal: async (dataInicio = null, dataFim = null, classeIds = null, empresaId = null, campanhaEventoId = null) => {
    const params = new URLSearchParams()
    if (dataInicio) params.append('data_inicio', dataInicio)
    if (dataFim) params.append('data_fim', dataFim)
    if (empresaId) params.append('empresa_id', empresaId.toString())
    if (campanhaEventoId) params.append('campanha_evento_id', campanhaEventoId.toString())
    if (classeIds && Array.isArray(classeIds) && classeIds.length > 0) {
      classeIds.forEach(id => {
        params.append('classe_ids', id.toString())
      })
    }
    const response = await api.get(`/dashboard/graficos/mensal?${params.toString()}`)
    return response.data
  },
  
  obterGraficoCategoria: async (dataInicio = null, dataFim = null, classeIds = null, empresaId = null, campanhaEventoId = null) => {
    const params = new URLSearchParams()
    if (dataInicio) params.append('data_inicio', dataInicio)
    if (dataFim) params.append('data_fim', dataFim)
    if (empresaId) params.append('empresa_id', empresaId.toString())
    if (campanhaEventoId) params.append('campanha_evento_id', campanhaEventoId.toString())
    if (classeIds && Array.isArray(classeIds) && classeIds.length > 0) {
      classeIds.forEach(id => {
        params.append('classe_ids', id.toString())
      })
    }
    const response = await api.get(`/dashboard/graficos/categoria?${params.toString()}`)
    return response.data
  },
  
  obterGraficoStatus: async (dataInicio = null, dataFim = null, classeIds = null, empresaId = null, campanhaEventoId = null) => {
    const params = new URLSearchParams()
    if (dataInicio) params.append('data_inicio', dataInicio)
    if (dataFim) params.append('data_fim', dataFim)
    if (empresaId) params.append('empresa_id', empresaId.toString())
    if (campanhaEventoId) params.append('campanha_evento_id', campanhaEventoId.toString())
    if (classeIds && Array.isArray(classeIds) && classeIds.length > 0) {
      classeIds.forEach(id => {
        params.append('classe_ids', id.toString())
      })
    }
    const response = await api.get(`/dashboard/graficos/status?${params.toString()}`)
    return response.data
  },
}



