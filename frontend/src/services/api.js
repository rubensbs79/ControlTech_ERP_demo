import axios from 'axios'
import { API_URL } from '../utils/constants'

/** Páginas onde 401 não deve disparar logout global (evita loop de reload). */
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

/** Evento ouvido pelo AuthContext — nunca use window.location aqui (causa loop). */
export const AUTH_SESSION_EXPIRED = 'controltech:auth-session-expired'

let last401HandledAt = 0
const DEBOUNCE_401_MS = 1000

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
    if (token && !config.url?.includes('/auth/heartbeat')) {
      window.dispatchEvent(new CustomEvent('api-activity'))
    }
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
      const reqUrl = (error.config?.url || '').toLowerCase()
      if (reqUrl.includes('/auth/login')) {
        return Promise.reject(error)
      }
      if (isPaginaPublicaAuth()) {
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
