import { useEffect, useRef, useCallback } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { configuracaoSistemaService } from '../services/configuracaoSistemaService'
import { authService } from '../services/authService'
import api from '../services/api'

// Páginas públicas que não devem desconectar
const PUBLIC_PAGES = ['/login', '/recuperar-senha', '/contribuir/', '/c/']

const isPublicPage = (pathname) => {
  const p = pathname.toLowerCase()
  return PUBLIC_PAGES.some((page) => p.startsWith(page))
}

export const useSessionControl = () => {
  const { isAuthenticated, loading: authLoading, logout } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  
  const timeoutWarningRef = useRef(null)
  const timeoutLogoutRef = useRef(null)
  const lastActivityRef = useRef(Date.now())
  const warningShownRef = useRef(false)
  const sessionTimeoutRef = useRef(5 * 60 * 1000) // Default 5 minutos em ms
  const warningTimeRef = useRef(4 * 60 * 1000) // Default 4 minutos em ms
  
  // Função para salvar dados não salvos (se houver)
  const saveUnsavedData = useCallback(async () => {
    try {
      // Verificar se há formulários com dados não salvos
      const forms = document.querySelectorAll('form')
      let hasUnsavedData = false
      
      forms.forEach(form => {
        // Verificar se há campos modificados
        const inputs = form.querySelectorAll('input, textarea, select')
        inputs.forEach(input => {
          if (input.value && input.value !== input.defaultValue) {
            hasUnsavedData = true
          }
        })
      })
      
      if (hasUnsavedData) {
        // Tentar salvar automaticamente (se possível)
        // Por enquanto, apenas logamos
        console.log('⚠️ Dados não salvos detectados, mas salvamento automático não implementado')
      }
    } catch (error) {
      console.error('Erro ao salvar dados não salvos:', error)
    }
  }, [])
  
  // Função para resetar timers
  const resetTimers = useCallback(() => {
    // Limpar timers existentes
    if (timeoutWarningRef.current) {
      clearTimeout(timeoutWarningRef.current)
      timeoutWarningRef.current = null
    }
    if (timeoutLogoutRef.current) {
      clearTimeout(timeoutLogoutRef.current)
      timeoutLogoutRef.current = null
    }
    
    warningShownRef.current = false
    
    // Se estiver em página pública ou não autenticado, não iniciar timers
    if (!isAuthenticated || isPublicPage(location.pathname)) {
      return
    }
    
    const now = Date.now()
    lastActivityRef.current = now
    
    // Timer para aviso (4 minutos)
    timeoutWarningRef.current = setTimeout(() => {
      if (!isPublicPage(location.pathname)) {
        warningShownRef.current = true
        const remainingSeconds = Math.ceil((sessionTimeoutRef.current - warningTimeRef.current) / 1000)
        const minutes = Math.floor(remainingSeconds / 60)
        const seconds = remainingSeconds % 60
        
        // Mostrar aviso
        if (window.confirm(
          `Sua sessão expirará em ${minutes} minuto(s) e ${seconds} segundo(s). ` +
          `Clique em "OK" para continuar ou "Cancelar" para fazer logout.`
        )) {
          // Usuário quer continuar - resetar timers
          resetTimers()
        } else {
          // Usuário escolheu cancelar - fazer logout
          saveUnsavedData().finally(() => {
            logout()
            navigate('/login')
          })
        }
      }
    }, warningTimeRef.current)
    
    // Timer para logout (5 minutos)
    timeoutLogoutRef.current = setTimeout(() => {
      if (!isPublicPage(location.pathname) && isAuthenticated) {
        saveUnsavedData().finally(() => {
          logout()
          navigate('/login', { 
            state: { 
              message: 'Sua sessão expirou por inatividade. Por favor, faça login novamente.' 
            } 
          })
        })
      }
    }, sessionTimeoutRef.current)
  }, [isAuthenticated, location.pathname, logout, navigate, saveUnsavedData])
  
  // Função para registrar atividade
  const registerActivity = useCallback(() => {
    if (!isAuthenticated || isPublicPage(location.pathname)) {
      return
    }
    
    const now = Date.now()
    const timeSinceLastActivity = now - lastActivityRef.current
    
    // Se passou mais de 30 segundos desde a última atividade, resetar timers
    // Isso evita resetar a cada movimento do mouse
    if (timeSinceLastActivity > 30000) {
      resetTimers()
    } else {
      lastActivityRef.current = now
    }
  }, [isAuthenticated, location.pathname, resetTimers])
  
  // Só após o AuthContext terminar initAuth — evita GET paralelo a /auth/me com token ruim
  useEffect(() => {
    if (authLoading) return

    const loadSessionConfig = async () => {
      try {
        const config = await configuracaoSistemaService.obter()
        if (config.tempo_sessao_minutos) {
          const timeoutMs = config.tempo_sessao_minutos * 60 * 1000
          sessionTimeoutRef.current = timeoutMs
          warningTimeRef.current = Math.max(timeoutMs - 60000, 60000)
        }
      } catch (error) {
        console.error('Erro ao carregar configuração de sessão:', error)
      }
    }

    loadSessionConfig()
  }, [authLoading])
  
  // Monitorar atividade do usuário
  useEffect(() => {
    if (authLoading || !isAuthenticated || isPublicPage(location.pathname)) {
      return
    }
    
    // Eventos de mouse, teclado e clique
    const events = ['mousedown', 'mousemove', 'keypress', 'scroll', 'touchstart', 'click']
    
    events.forEach(event => {
      document.addEventListener(event, registerActivity, { passive: true })
    })
    
    // Ouvir eventos de atividade da API
    const handleApiActivity = () => {
      registerActivity()
    }
    window.addEventListener('api-activity', handleApiActivity)
    
    // Iniciar timers
    resetTimers()
    
    // Enviar heartbeat a cada 30 segundos
    const heartbeatInterval = setInterval(async () => {
      if (isAuthenticated && !isPublicPage(location.pathname)) {
        try {
          await authService.heartbeat()
          registerActivity()
        } catch (error) {
          // Se o heartbeat falhar, pode ser que a sessão expirou
          console.error('Erro no heartbeat:', error)
        }
      }
    }, 30000)
    
    return () => {
      // Limpar event listeners
      events.forEach(event => {
        document.removeEventListener(event, registerActivity)
      })
      
      // Limpar listener de eventos da API
      window.removeEventListener('api-activity', handleApiActivity)
      
      // Limpar timers
      if (timeoutWarningRef.current) {
        clearTimeout(timeoutWarningRef.current)
      }
      if (timeoutLogoutRef.current) {
        clearTimeout(timeoutLogoutRef.current)
      }
      
      // Limpar intervalo de heartbeat
      clearInterval(heartbeatInterval)
    }
  }, [authLoading, isAuthenticated, location.pathname, registerActivity, resetTimers])
  
  // Resetar timers quando a rota mudar (mas não em páginas públicas)
  useEffect(() => {
    if (authLoading) return
    if (isAuthenticated && !isPublicPage(location.pathname)) {
      resetTimers()
    }
  }, [location.pathname, isAuthenticated, resetTimers, authLoading])
}

