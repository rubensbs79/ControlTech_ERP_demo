import axios from 'axios'
import { API_URL } from '../utils/constants'

/** Evita reload em loop: /Login ≠ /login em includes() */
function isPaginaPublicaAuth() {
  if (typeof window === 'undefined') return false
  const p = window.location.pathname.toLowerCase()
  return (
    p === '/login' ||
    p.startsWith('/login/') ||
    p.startsWith('/recuperar-senha') ||
    p.startsWith('/contribuir/')
  )
}

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60000, // 60 segundos de timeout (aumentado para debug)
  withCredentials: false,
})

// Interceptor para adicionar token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    console.log(`🌐 ${config.method?.toUpperCase()} ${config.url}`, config.params || config.data || '')
    
    // Disparar evento de atividade para controle de sessão
    if (token && !config.url?.includes('/auth/heartbeat')) {
      window.dispatchEvent(new CustomEvent('api-activity'))
    }
    
    return config
  },
  (error) => {
    console.error('❌ Erro no interceptor de request:', error)
    return Promise.reject(error)
  }
)

// Interceptor para tratar erros
api.interceptors.response.use(
  (response) => {
    console.log(`✅ ${response.config.method?.toUpperCase()} ${response.config.url} - ${response.status}`)
    
    // Disparar evento de atividade para controle de sessão
    if (response.config.headers.Authorization && !response.config.url?.includes('/auth/heartbeat')) {
      window.dispatchEvent(new CustomEvent('api-activity'))
    }
    
    return response
  },
  (error) => {
    console.error(`❌ Erro na resposta ${error.config?.method?.toUpperCase()} ${error.config?.url}:`, {
      status: error.response?.status,
      statusText: error.response?.statusText,
      data: error.response?.data,
      message: error.message,
      code: error.code
    })
    
    // Só tratar 401 se for uma resposta do servidor (não timeout)
    if (error.response?.status === 401) {
      const reqUrl = (error.config?.url || '').toLowerCase()
      // Não forçar reload na tela de login/recuperação/contribuição pública
      if (reqUrl.includes('/auth/login')) {
        return Promise.reject(error)
      }
      if (isPaginaPublicaAuth()) {
        return Promise.reject(error)
      }
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.replace('/login')
    }
    
    // Timeout não deve redirecionar - deixar o componente tratar
    if (error.code === 'ECONNABORTED' || error.message?.includes('timeout')) {
      // Apenas logar, não redirecionar
      console.warn('Timeout na requisição:', error.config?.url)
    }
    return Promise.reject(error)
  }
)

export default api






