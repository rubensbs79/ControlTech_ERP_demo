import React, { createContext, useContext, useState, useEffect, useMemo, useCallback } from 'react'
import { sindicatoService } from '../services/sindicatoService'
import { useAuth } from './AuthContext'
import { SELECAO_EMPRESA_OBRIGATORIA_KEY } from '../utils/constants'

const SindicatoContext = createContext(null)

export const useSindicato = () => {
  const context = useContext(SindicatoContext)
  if (!context) {
    throw new Error('useSindicato deve ser usado dentro de SindicatoProvider')
  }
  return context
}

export const SindicatoProvider = ({ children }) => {
  const { loading: authLoading, isAuthenticated, user, resolveTipoUsuario } = useAuth()
  // Deve reagir quando `user` carregar após o login; IIFE na montagem deixava master como false para sempre.
  const isMasterUser = useMemo(() => {
    const t = resolveTipoUsuario(user)
    return t === 'master' || user?.is_master === true
  }, [user, resolveTipoUsuario])
  const [sindicato, setSindicato] = useState({ 
    nome_menu_sindicato: 'Sindicato',
    nome_botao_contribuicoes: 'Contribuições',
    nome_botao_minhas_contribuicoes: 'Minhas Contribuições'
  })
  const [loading, setLoading] = useState(false)
  // Carregar empresa selecionada do localStorage se existir
  const [empresaIdSelecionada, setEmpresaIdSelecionadaState] = useState(() => {
    const saved = localStorage.getItem('empresaIdSelecionada')
    if (!saved) return null
    const n = parseInt(saved, 10)
    return Number.isNaN(n) ? null : n
  })
  const [empresas, setEmpresas] = useState([])
  /** Lista /sindicato/listar para master — gate usa para não abrir select vazio. */
  const [loadingEmpresas, setLoadingEmpresas] = useState(false)

  // Wrapper para setEmpresaIdSelecionada que também salva no localStorage
  const setEmpresaIdSelecionada = useCallback((empresaId) => {
    if (empresaId) {
      localStorage.setItem('empresaIdSelecionada', empresaId.toString())
    } else {
      localStorage.removeItem('empresaIdSelecionada')
    }
    setEmpresaIdSelecionadaState(empresaId)
  }, [])

  // Após login, Login pode gravar empresaId no storage antes do estado React atualizar — alinha tenant na mesma navegação.
  useEffect(() => {
    if (authLoading || !isAuthenticated) return
    if (typeof window !== 'undefined' && sessionStorage.getItem(SELECAO_EMPRESA_OBRIGATORIA_KEY) === '1') {
      return
    }
    const saved = localStorage.getItem('empresaIdSelecionada')
    if (!saved) return
    const id = parseInt(saved, 10)
    if (Number.isNaN(id)) return
    setEmpresaIdSelecionadaState((prev) => (prev === id ? prev : id))
  }, [authLoading, isAuthenticated])

  const carregarSindicato = async (empresaId = null) => {
    try {
      setLoading(true)
      const data = await sindicatoService.obter(empresaId)
      setSindicato(data)
      if (empresaId) {
        // Só atualizar se for diferente do valor atual (evita loops)
        if (empresaIdSelecionada !== empresaId) {
          setEmpresaIdSelecionada(empresaId)
        }
      } else if (data?.id) {
        // Se não especificou empresa_id mas recebeu dados, usar o ID da empresa recebida
        // Mas só se não tiver empresa já selecionada no localStorage
        const saved = localStorage.getItem('empresaIdSelecionada')
        if (!saved || !empresaIdSelecionada) {
          setEmpresaIdSelecionada(data.id)
        }
      }
    } catch (error) {
      // Se não existir ou não autenticado, usar valores padrão
      if (error.response?.status !== 401 && error.response?.status !== 403) {
        setSindicato({
          nome_menu_sindicato: 'Sindicato',
          nome_fantasia: 'Sindicato',
          nome_botao_contribuicoes: 'Contribuições',
          nome_botao_minhas_contribuicoes: 'Minhas Contribuições',
        })
      }
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    // Aguardar autenticação terminar antes de fazer requisições
    if (authLoading) {
      return
    }

    // Se não estiver autenticado, não fazer requisições
    if (!isAuthenticated) {
      setSindicato({ nome_menu_sindicato: 'Sindicato' })
      setEmpresas([])
      setLoadingEmpresas(false)
      setLoading(false)
      return
    }

    // Carregar dados quando o componente for montado e usuário estiver autenticado
    const init = async () => {
      // Se for master, carregar lista de empresas e sindicato da empresa selecionada (quando existir).
      if (isMasterUser) {
        try {
          const exigeSelecaoAposLogin =
            typeof window !== 'undefined' && sessionStorage.getItem(SELECAO_EMPRESA_OBRIGATORIA_KEY) === '1'
          setLoadingEmpresas(true)
          const empresas = await sindicatoService.listar()
          setEmpresas(empresas || [])
          if (empresas.length > 0) {
            const ids = new Set((empresas || []).map((e) => Number(e.id)))
            // SEMPRE priorizar o valor do localStorage (que já está em empresaIdSelecionada)
            // Não sobrescrever se já tiver um valor salvo
            let empresaIdParaUsar = empresaIdSelecionada
            
            // Se não tiver empresa selecionada, verificar localStorage diretamente
            if (!empresaIdParaUsar) {
              const saved = localStorage.getItem('empresaIdSelecionada')
              if (saved) {
                empresaIdParaUsar = parseInt(saved, 10)
                // Atualizar estado se encontrar no localStorage
                setEmpresaIdSelecionadaState(empresaIdParaUsar)
              }
            }

            // Se o localStorage tiver uma empresa que não existe mais, limpar e forçar seleção.
            if (empresaIdParaUsar && !ids.has(Number(empresaIdParaUsar))) {
              setEmpresaIdSelecionada(null)
              empresaIdParaUsar = null
            }

            // Uma empresa só: sempre fixar tenant (não exige confirmação no gate). Flag antiga no sessionStorage não pode deixar lista vazia.
            if (!empresaIdParaUsar && empresas.length === 1) {
              empresaIdParaUsar = empresas[0].id
              setEmpresaIdSelecionada(empresaIdParaUsar)
              try {
                sessionStorage.removeItem(SELECAO_EMPRESA_OBRIGATORIA_KEY)
              } catch {
                /* ignore */
              }
            }

            if (empresaIdParaUsar) {
              await carregarSindicato(empresaIdParaUsar)
            } else {
              // Master sem empresa selecionada: manter dados default; a UI (gate) força seleção.
              setSindicato({
                nome_menu_sindicato: 'Sindicato',
                nome_botao_contribuicoes: 'Contribuições',
                nome_botao_minhas_contribuicoes: 'Minhas Contribuições',
              })
              setLoading(false)
            }
          } else {
            await carregarSindicato()
          }
        } catch (error) {
          console.error('Erro ao inicializar empresas para master:', error)
          setEmpresas([])
          // Se erro for timeout ou conexão, não tentar novamente
          if (error.code === 'ECONNABORTED' || error.message?.includes('timeout')) {
            console.warn('Timeout ao carregar empresas, usando valores padrão')
            setSindicato({ 
              nome_menu_sindicato: 'Sindicato',
              nome_botao_contribuicoes: 'Contribuições',
              nome_botao_minhas_contribuicoes: 'Minhas Contribuições'
            })
            setLoading(false)
            return
          }
          await carregarSindicato()
        } finally {
          setLoadingEmpresas(false)
        }
      } else {
        try {
          await carregarSindicato()
        } catch (error) {
          // Se erro for timeout ou conexão, não tentar novamente
          if (error.code === 'ECONNABORTED' || error.message?.includes('timeout')) {
            console.warn('Timeout ao carregar sindicato, usando valores padrão')
            setSindicato({ 
              nome_menu_sindicato: 'Sindicato',
              nome_botao_contribuicoes: 'Contribuições',
              nome_botao_minhas_contribuicoes: 'Minhas Contribuições'
            })
            setLoading(false)
          }
        }
      }
    }
    init()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [authLoading, isAuthenticated, isMasterUser, user?.id])

  const atualizarSindicato = (data) => {
    setSindicato(data)
  }

  const nomeMenuSindicato = sindicato?.nome_menu_sindicato || 'Sindicato'
  const nomeSistema = sindicato?.nome_sistema || sindicato?.nome_fantasia || 'ERP Sindicato'
  const nomeBotaoContribuicoes = sindicato?.nome_botao_contribuicoes || 'Contribuições'
  const nomeBotaoMinhasContribuicoes = sindicato?.nome_botao_minhas_contribuicoes || 'Minhas Contribuições'
  const logomarcaPath = sindicato?.logomarca_path || null
  const logomarcaSidebarPath = sindicato?.logomarca_sidebar_path || null

  return (
    <SindicatoContext.Provider
      value={{
        sindicato,
        loading,
        nomeMenuSindicato,
        nomeSistema,
        nomeBotaoContribuicoes,
        nomeBotaoMinhasContribuicoes,
        logomarcaPath,
        logomarcaSidebarPath,
        carregarSindicato,
        atualizarSindicato,
        empresaIdSelecionada,
        setEmpresaIdSelecionada,
        empresas,
        loadingEmpresas,
      }}
    >
      {children}
    </SindicatoContext.Provider>
  )
}
