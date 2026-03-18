import api from './api'

export const relatorioDespesasService = {
  obterAnalitico: async (dataInicio, dataFim, agrupamento = 'cronologico', tipoId = null, usuarioIds = null, campanhaEventoId = null) => {
    const params = new URLSearchParams()
    params.append('data_inicio', dataInicio)
    params.append('data_fim', dataFim)
    params.append('agrupamento', agrupamento)
    if (tipoId) params.append('tipo_id', tipoId)
    // Adicionar cada ID de usuário como parâmetro separado (FastAPI espera parâmetros repetidos)
    if (usuarioIds && Array.isArray(usuarioIds) && usuarioIds.length > 0) {
      usuarioIds.forEach(id => {
        params.append('usuario_ids', id.toString())
      })
    }
    if (campanhaEventoId) params.append('campanha_evento_id', campanhaEventoId.toString())
    const response = await api.get(`/relatorios/despesas/analitico?${params.toString()}`)
    return response.data
  },
  
  exportarCSV: async (dataInicio, dataFim, agrupamento = 'cronologico', tipoId = null, usuarioIds = null, campanhaEventoId = null) => {
    const params = new URLSearchParams()
    params.append('data_inicio', dataInicio)
    params.append('data_fim', dataFim)
    params.append('agrupamento', agrupamento)
    if (tipoId) params.append('tipo_id', tipoId)
    if (usuarioIds && Array.isArray(usuarioIds) && usuarioIds.length > 0) {
      usuarioIds.forEach(id => {
        params.append('usuario_ids', id.toString())
      })
    }
    if (campanhaEventoId) params.append('campanha_evento_id', campanhaEventoId.toString())
    const response = await api.get(`/relatorios/despesas/exportar/csv?${params.toString()}`, {
      responseType: 'blob',
    })
    
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `relatorio_despesas_${dataInicio}_${dataFim}_analitico_${agrupamento}.csv`)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  },
  
  exportarPDF: async (dataInicio, dataFim, agrupamento = 'cronologico', tipoId = null, usuarioIds = null, campanhaEventoId = null) => {
    const params = new URLSearchParams()
    params.append('data_inicio', dataInicio)
    params.append('data_fim', dataFim)
    params.append('agrupamento', agrupamento)
    if (tipoId) params.append('tipo_id', tipoId)
    if (usuarioIds && Array.isArray(usuarioIds) && usuarioIds.length > 0) {
      usuarioIds.forEach(id => {
        params.append('usuario_ids', id.toString())
      })
    }
    if (campanhaEventoId) params.append('campanha_evento_id', campanhaEventoId.toString())
    const response = await api.get(`/relatorios/despesas/exportar/pdf?${params.toString()}`, {
      responseType: 'blob',
    })
    
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `relatorio_despesas_${dataInicio}_${dataFim}_analitico_${agrupamento}.pdf`)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  },
}






