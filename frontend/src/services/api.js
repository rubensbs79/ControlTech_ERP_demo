import axios from 'axios'
import { API_URL } from '../utils/constants'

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

export const AUTH_SESSION_EXPIRED = 'controltech:auth-session-expired'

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
        return Promise.reject(error)
      }
      if (isPaginaPublicaAuth()) {
        return Promise.reject(error)
      }
      // Só logout global se esta requisição enviou Bearer (sessão ativa).
      // Sem isso, 401 em endpoints públicos ou corridas iniciais geram loop de "reload".
      const authHeader =
        error.config?.headers?.Authorization ||
        error.config?.headers?.authorization
      if (!authHeader) {
        return Promise.reject(error)
      }
      const now = Date.now()
      if (now - last401HandledAt < DEBOUNCE_401_MS) {
        return Promise.reject(error)
      }
      last401HandledAt = now
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.dispatchEvent(new CustomEvent(AUTH_SESSION_EXPIRED))
    }
    return Promise.reject(error)
  }
)

export default api
