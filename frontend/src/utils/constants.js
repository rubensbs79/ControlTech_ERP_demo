// Em desenvolvimento (modo dev), usar proxy do Vite através de URL relativa
// Em produção, usar o domínio ou IP configurado
// Em dev, o proxy do Vite redireciona /api para o backend (porta padrão 8102, via vite.config.js)
/**
 * Base da API deve terminar em `/api` (rotas FastAPI: /api/auth/..., /api/contribuicoes/...).
 * Se VITE_API_URL for `http://host:8202` sem `/api`, as chamadas viram `/auth/login` no backend → 404.
 */
/** Master: após login, força o modal de empresa (EmpresaSelectorGate) até confirmar. */
export const SELECAO_EMPRESA_OBRIGATORIA_KEY = 'selecaoEmpresaObrigatoriaAposLogin'

function normalizeApiBase(raw) {
  const fallback = '/api'
  if (raw == null) return fallback
  const s = String(raw).trim().replace(/\/+$/, '')
  if (s === '') return fallback
  if (s === '/api' || s.endsWith('/api')) return s
  return `${s}/api`
}

export const API_URL = normalizeApiBase(import.meta.env.VITE_API_URL)

export const USER_ROLES = {
  ADMIN: 'admin',
  COMUM: 'comum'
}

export const CONTRIB_STATUS = {
  PENDENTE: 'pendente',
  APROVADO: 'aprovado',
  REPROVADO: 'reprovado'
}

export const CONTRIB_STATUS_LABELS = {
  [CONTRIB_STATUS.PENDENTE]: 'Pendente',
  [CONTRIB_STATUS.APROVADO]: 'Aprovado',
  [CONTRIB_STATUS.REPROVADO]: 'Reprovado'
}

export const CONTRIB_STATUS_COLORS = {
  [CONTRIB_STATUS.PENDENTE]: 'warning',
  [CONTRIB_STATUS.APROVADO]: 'success',
  [CONTRIB_STATUS.REPROVADO]: 'error'
}

/**
 * Constrói URL completa para arquivos (uploads, logomarcas, etc)
 * @param {string} filePath - Path do arquivo (pode conter /api/ ou não, ou ser URL completa)
 * @returns {string} URL completa do arquivo
 */
export const buildFileUrl = (filePath) => {
  if (!filePath) return null
  
  // Se já for uma URL completa (http:// ou https://), extrair apenas o path
  if (filePath.startsWith('http://') || filePath.startsWith('https://')) {
    try {
      const url = new URL(filePath)
      filePath = url.pathname
    } catch (e) {
      // Se não conseguir fazer parse, usar como está
      console.warn('URL inválida:', filePath)
    }
  }
  
  // Se já começar com /api/, usar diretamente (o proxy do Vite cuida do resto em dev)
  if (filePath.startsWith('/api/')) {
    return filePath
  }
  
  // Se começar com /api sem barra, adicionar barra
  if (filePath.startsWith('/api')) {
    return filePath
  }
  
  // Garantir que path começa com /
  let path = filePath
  if (!path.startsWith('/')) {
    path = '/' + path
  }
  
  // Em desenvolvimento, usar /api (o proxy do Vite redireciona)
  // Em produção, usar a URL completa
  if (import.meta.env.DEV || API_URL.startsWith('/')) {
    return `/api${path}`
  }
  
  // Em produção com URL completa
  const baseUrl = API_URL.replace(/\/api\/?$/, '')
  return `${baseUrl}/api${path}`
}


