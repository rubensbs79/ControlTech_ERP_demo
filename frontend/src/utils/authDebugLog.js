/**
 * Log persistente para diagnosticar loop de auth (sessionStorage + console).
 * Ative o painel: ?debug=1 na URL ou localStorage.setItem('CONTROLTECH_DEBUG','1')
 */
const KEY = 'controltech_auth_debug'
const MAX = 150
let lines = []

try {
  const raw = sessionStorage.getItem(KEY)
  if (raw) {
    const parsed = JSON.parse(raw)
    if (Array.isArray(parsed)) lines = parsed.slice(-MAX)
  }
} catch {
  /* ignore */
}

function persist() {
  try {
    sessionStorage.setItem(KEY, JSON.stringify(lines.slice(-MAX)))
  } catch {
    /* quota */
  }
}

export function authDebugLog(msg) {
  const line = `${new Date().toISOString()} ${String(msg)}`
  lines.push(line)
  if (lines.length > MAX) lines.shift()
  persist()
  console.warn('[AuthDebug]', line)
}

export function getAuthDebugLines() {
  return [...lines]
}

export function clearAuthDebugLines() {
  lines = []
  try {
    sessionStorage.removeItem(KEY)
  } catch {
    /* ignore */
  }
}

export function isAuthDebugEnabled() {
  if (typeof window === 'undefined') return false
  try {
    if (localStorage.getItem('CONTROLTECH_DEBUG') === '1') return true
    return new URLSearchParams(window.location.search).get('debug') === '1'
  } catch {
    return false
  }
}
