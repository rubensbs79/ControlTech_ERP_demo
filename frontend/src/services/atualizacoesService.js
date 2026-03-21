import api from './api'

export const atualizacoesService = {
  obterStatus: async () => {
    const { data } = await api.get('/atualizacoes/status')
    return data
  },

  solicitar: async (targetVersion, note = '') => {
    const { data } = await api.post('/atualizacoes/solicitar', {
      target_version: targetVersion,
      note: note || '',
    })
    return data
  },

  registrar: async (version) => {
    const { data } = await api.post('/atualizacoes/registrar', {
      version,
    })
    return data
  },
}
