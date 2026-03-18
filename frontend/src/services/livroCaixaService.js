import api from './api'

export const livroCaixaService = {
  obterAnalitico: async (dataInicio, dataFim, incluirFechamentos = true, campanhaEventoId = null) => {
    const params = {
      data_inicio: dataInicio,
      data_fim: dataFim,
      incluir_fechamentos: incluirFechamentos,
    }
    if (campanhaEventoId) params.campanha_evento_id = campanhaEventoId
    const response = await api.get('/livro-caixa/analitico', { params })
    return response.data
  },
  
  obterSintetico: async (dataInicio, dataFim, incluirFechamentos = true, campanhaEventoId = null) => {
    const params = {
      data_inicio: dataInicio,
      data_fim: dataFim,
      incluir_fechamentos: incluirFechamentos,
    }
    if (campanhaEventoId) params.campanha_evento_id = campanhaEventoId
    const response = await api.get('/livro-caixa/sintetico', { params })
    return response.data
  },
  
  exportarCSV: async (dataInicio, dataFim, tipo = 'analitico', campanhaEventoId = null) => {
    const params = {
      data_inicio: dataInicio,
      data_fim: dataFim,
      tipo: tipo,
    }
    if (campanhaEventoId) params.campanha_evento_id = campanhaEventoId
    const response = await api.get('/livro-caixa/exportar/csv', {
      params,
      responseType: 'blob',
    })
    
    // Criar link de download
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `livro_caixa_${dataInicio}_${dataFim}_${tipo}.csv`)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  },
  
  exportarPDF: async (dataInicio, dataFim, tipo = 'analitico', campanhaEventoId = null) => {
    const params = {
      data_inicio: dataInicio,
      data_fim: dataFim,
      tipo: tipo,
    }
    if (campanhaEventoId) params.campanha_evento_id = campanhaEventoId
    const response = await api.get('/livro-caixa/exportar/pdf', {
      params,
      responseType: 'blob',
    })
    
    // Criar link de download
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `livro_caixa_${dataInicio}_${dataFim}_${tipo}.pdf`)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  },
}

