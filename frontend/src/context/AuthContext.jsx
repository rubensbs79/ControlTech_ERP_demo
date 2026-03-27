import React, { createContext, useContext, useState, useEffect, useCallback } from 'react'
import { authService } from '../services/authService'
import { toast } from 'react-toastify'
import { SELECAO_EMPRESA_OBRIGATORIA_KEY } from '../utils/constants'

const AuthContext = createContext(null)

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth deve ser usado dentro de AuthProvider')
  }
  return context
}

export const AuthProvider = ({ children }) => {
  const resolveTipoUsuario = useCallback((u) => {
    const raw =
      u?.tipo_usuario_str ??
      u?.tipo_usuario?.value ??
      u?.tipo_usuario?.name ??
      u?.tipo_usuario ??
      ''
    return String(raw).toLowerCase()
  }, [])

  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [isAuthenticated, setIsAuthenticated] = useState(false)

  // 401 no axios limpa só localStorage; sincroniza React sem evento global (evita loop).
  useEffect(() => {
    if (!isAuthenticated) return
    const id = setInterval(() => {
      try {
        if (!localStorage.getItem('token')) {
          setUser(null)
          setIsAuthenticated(false)
        }
      } catch {
        /* ignore */
      }
    }, 600)
    return () => clearInterval(id)
  }, [isAuthenticated])

  useEffect(() => {
    let mounted = true

    const initAuth = async () => {
      try {
        const token = localStorage.getItem('token')
        const savedUser = localStorage.getItem('user')

        if (token && savedUser) {
          try {
            const userData = await authService.getMe()
            if (mounted) {
              setUser(userData)
              setIsAuthenticated(true)
            }
          } catch (error) {
            console.error('Erro ao verificar autenticação:', error)
            if (mounted) {
              localStorage.removeItem('token')
              localStorage.removeItem('user')
              setUser(null)
              setIsAuthenticated(false)
            }
          }
        } else {
          if (mounted) {
            setUser(null)
            setIsAuthenticated(false)
          }
        }
      } catch (error) {
        console.error('Erro na inicialização de autenticação:', error)
        if (mounted) {
          setUser(null)
          setIsAuthenticated(false)
        }
      } finally {
        if (mounted) {
          setLoading(false)
        }
      }
    }

    initAuth()

    return () => {
      mounted = false
    }
  }, [])

  const login = async (email, senha, token = null) => {
    try {
      console.log('🔐 Tentando fazer login com:', email)
      
      let access_token = token
      let empresasFromLogin = undefined

      // Se não recebeu token, fazer login normalmente
      if (!access_token) {
        const response = await authService.login(email, senha)
        console.log('✅ Login resposta recebida:', response)

        // Se a resposta requer seleção de empresa, retornar isso
        if (response.requires_empresa_selection) {
          return {
            success: false,
            requires_empresa_selection: true,
            empresas: response.empresas,
          }
        }

        empresasFromLogin = response.empresas
        access_token = response.token?.access_token || response.access_token
        if (!access_token) {
          throw new Error('Token não recebido do servidor')
        }
      }
      
      localStorage.setItem('token', access_token)
      console.log('💾 Token salvo no localStorage')
      
      console.log('🔍 Tentando obter dados do usuário...')
      try {
        const userData = await authService.getMe()
        console.log('✅ Dados do usuário recebidos:', userData)
        
        setUser(userData)
        setIsAuthenticated(true)
        localStorage.setItem('user', JSON.stringify(userData))
        
        toast.success('Login realizado com sucesso!')
        return { success: true, empresas: empresasFromLogin }
      } catch (getMeError) {
        console.error('❌ Erro ao obter dados do usuário:', getMeError)
        // Mesmo se getMe falhar, manter o token e tentar continuar
        // Isso pode acontecer se houver problemas de conexão temporários
        throw new Error('Erro ao obter dados do usuário após login. Tente novamente.')
      }
    } catch (error) {
      console.error('❌ Erro no login:', error)
      console.error('❌ Erro completo:', {
        message: error.message,
        response: error.response,
        data: error.response?.data,
        status: error.response?.status
      })
      
      let message = 'Erro ao fazer login'
      
      if (error.response) {
        // Erro de resposta do servidor
        message = error.response?.data?.detail || error.response?.data?.message || `Erro ${error.response.status}`
      } else if (error.request) {
        // Erro de conexão
        message = 'Não foi possível conectar ao servidor. Verifique se o backend está rodando.'
        console.error('❌ Requisição feita mas sem resposta:', error.request)
      } else {
        // Outro erro
        message = error.message || 'Erro ao fazer login'
      }
      
      toast.error(message)
      return { success: false, error: message }
    }
  }

  const logout = async () => {
    try {
      await authService.logout()
    } catch (error) {
      console.error('Erro ao fazer logout:', error)
    } finally {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      try {
        sessionStorage.removeItem(SELECAO_EMPRESA_OBRIGATORIA_KEY)
      } catch {
        /* ignore */
      }
      setUser(null)
      setIsAuthenticated(false)
      toast.info('Logout realizado com sucesso!')
    }
  }

  const updateUser = (userData) => {
    setUser(userData)
    localStorage.setItem('user', JSON.stringify(userData))
  }

  const isAdmin = useCallback(() => {
    const t = resolveTipoUsuario(user)
    return t === 'admin' || t === 'master'
  }, [user, resolveTipoUsuario])

  const isMaster = useCallback(() => {
    const t = resolveTipoUsuario(user)
    return t === 'master' || user?.is_master === true
  }, [user, resolveTipoUsuario])

  const value = {
    user,
    loading,
    isAuthenticated,
    login,
    logout,
    updateUser,
    resolveTipoUsuario,
    isAdmin,
    isMaster,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

