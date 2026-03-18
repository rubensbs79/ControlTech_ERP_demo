import api from './api'

export const relatorioContribuicoesService = {
  obterAnalitico: async (dataInicio, dataFim, agrupamento = 'cronologico', statusFilter = null, categoriaId = null, usuarioIds = null, classeIds = null, campanhaEventoId = null) => {
    const params = new URLSearchParams()
    params.append('data_inicio', dataInicio)
    params.append('data_fim', dataFim)
    params.append('agrupamento', agrupamento)
    if (statusFilter) params.append('status_filter', statusFilter)
    if (categoriaId) params.append('categoria_id', categoriaId)
    // Adicionar cada ID de usuário como parâmetro separado (FastAPI espera parâmetros repetidos)
    if (usuarioIds && Array.isArray(usuarioIds) && usuarioIds.length > 0) {
      usuarioIds.forEach(id => {
        params.append('usuario_ids', id.toString())
      })
    }
    // Adicionar cada ID de classe como parâmetro separado (FastAPI espera parâmetros repetidos)
    if (classeIds && Array.isArray(classeIds) && classeIds.length > 0) {
      classeIds.forEach(id => {
        params.append('classe_ids', id.toString())
      })
    }
    if (campanhaEventoId) params.append('campanha_evento_id', campanhaEventoId.toString())
    const response = await api.get(`/relatorios/contribuicoes/analitico?${params.toString()}`)
    return response.data
  },
  
  exportarCSV: async (dataInicio, dataFim, agrupamento = 'cronologico', statusFilter = null, categoriaId = null, usuarioIds = null, classeIds = null, campanhaEventoId = null) => {
    const params = new URLSearchParams()
    params.append('data_inicio', dataInicio)
    params.append('data_fim', dataFim)
    params.append('agrupamento', agrupamento)
    if (statusFilter) params.append('status_filter', statusFilter)
    if (categoriaId) params.append('categoria_id', categoriaId)
    if (usuarioIds && Array.isArray(usuarioIds) && usuarioIds.length > 0) {
      usuarioIds.forEach(id => {
        params.append('usuario_ids', id.toString())
      })
    }
    if (classeIds && Array.isArray(classeIds) && classeIds.length > 0) {
      classeIds.forEach(id => {
        params.append('classe_ids', id.toString())
      })
    }
    if (campanhaEventoId) params.append('campanha_evento_id', campanhaEventoId.toString())
    const response = await api.get(`/relatorios/contribuicoes/exportar/csv?${params.toString()}`, {
      responseType: 'blob',
    })
    
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `relatorio_contribuicoes_${dataInicio}_${dataFim}_analitico_${agrupamento}.csv`)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  },
  
  exportarPDF: async (dataInicio, dataFim, agrupamento = 'cronologico', statusFilter = null, categoriaId = null, usuarioIds = null, classeIds = null, campanhaEventoId = null) => {
    const params = new URLSearchParams()
    params.append('data_inicio', dataInicio)
    params.append('data_fim', dataFim)
    params.append('agrupamento', agrupamento)
    if (statusFilter) params.append('status_filter', statusFilter)
    if (categoriaId) params.append('categoria_id', categoriaId)
    if (usuarioIds && Array.isArray(usuarioIds) && usuarioIds.length > 0) {
      usuarioIds.forEach(id => {
        params.append('usuario_ids', id.toString())
      })
    }
    if (classeIds && Array.isArray(classeIds) && classeIds.length > 0) {
      classeIds.forEach(id => {
        params.append('classe_ids', id.toString())
      })
    }
    if (campanhaEventoId) params.append('campanha_evento_id', campanhaEventoId.toString())
    const response = await api.get(`/relatorios/contribuicoes/exportar/pdf?${params.toString()}`, {
      responseType: 'blob',
    })
    
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `relatorio_contribuicoes_${dataInicio}_${dataFim}_analitico_${agrupamento}.pdf`)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  },
}
