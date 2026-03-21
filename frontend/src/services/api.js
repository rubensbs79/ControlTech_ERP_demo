import axios from 'axios'
import { API_URL } from '../utils/constants'
import { authDebugLog } from '../utils/authDebugLog'

/** Páginas onde 401 não deve disparar logout global. */
export function isPaginaPublicaAuth() {
  if (typeof window === 'undefined') return false
  const p = window.location.pathname.toLowerCase()
  return (
    p === '/login' ||
    p.startsWith('/login/') ||
    p.startsWith('/recuperar-senha') ||
    p.startsWith('/contribuir/') ||
    p.startsWith('/c/')
  )
}

function is401IgnoradoParaLogoutGlobal(reqUrl) {
  const u = reqUrl.toLowerCase()
  if (u.includes('/auth/me')) return true
  if (u.includes('/auth/login')) return true
  return false
}

let last401HandledAt = 0
const DEBOUNCE_401_MS = 2500

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60000,
  withCredentials: false,
})

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    // Não disparar api-activity em todo request — evita cascata com useSessionControl
    return config
  },
  (error) => Promise.reject(error)
)

api.interceptors.response.use(
  (response) => {
    if (response.config.headers.Authorization && !response.config.url?.includes('/auth/heartbeat')) {
      window.dispatchEvent(new CustomEvent('api-activity'))
    }
    return response
  },
  (error) => {
    if (error.response?.status === 401) {
      const reqUrl = error.config?.url || ''
      if (is401IgnoradoParaLogoutGlobal(reqUrl)) {
        authDebugLog(`401 ignorado (endpoint): ${reqUrl}`)
        return Promise.reject(error)
      }
      if (isPaginaPublicaAuth()) {
        authDebugLog(`401 em página pública: ${reqUrl}`)
        return Promise.reject(error)
      }
      // Só logout global se esta requisição enviou Bearer (sessão ativa).
      // Sem isso, 401 em endpoints públicos ou corridas iniciais geram loop de "reload".
      const authHeader =
        error.config?.headers?.Authorization ||
        error.config?.headers?.authorization
      if (!authHeader) {
        authDebugLog(`401 sem Bearer no request: ${reqUrl}`)
        return Promise.reject(error)
      }
      const now = Date.now()
      if (now - last401HandledAt < DEBOUNCE_401_MS) {
        authDebugLog(`401 debounce (sem limpar de novo): ${reqUrl}`)
        return Promise.reject(error)
      }
      last401HandledAt = now
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      authDebugLog(`401 global: storage limpo (AuthContext sincroniza por polling) url=${reqUrl}`)
    }
    return Promise.reject(error)
  }
)

export default api
