import api from './api'

export const authService = {
  login: async (email, senha) => {
    const response = await api.post('/auth/login', { email, senha })
    return response.data
  },
  
  loginComEmpresa: async (email, senha, empresaId) => {
    const response = await api.post('/auth/login-com-empresa', { email, senha, empresa_id: empresaId })
    return response.data
  },
  
  recuperarSenha: async (email) => {
    const response = await api.post('/auth/recuperar-senha', { email })
    return response.data
  },
  
  redefinirSenha: async (token, novaSenha) => {
    const response = await api.post('/auth/redefinir-senha', { token, nova_senha: novaSenha })
    return response.data
  },
  
  cadastroPublico: async (dados) => {
    const response = await api.post('/auth/cadastro-publico', dados)
    return response.data
  },
  
  getMe: async () => {
    const response = await api.get('/auth/me')
    return response.data
  },
  
  heartbeat: async () => {
    const response = await api.post('/auth/heartbeat')
    return response.data
  },
  
  logout: async () => {
    const response = await api.post('/auth/logout')
    return response.data
  },
}
