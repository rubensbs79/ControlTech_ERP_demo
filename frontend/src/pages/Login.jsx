import React, { useState, useEffect } from 'react'
import {
  Container,
  Paper,
  TextField,
  Button,
  Typography,
  Box,
  Alert,
  Link,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material'
import { useAuth } from '../context/AuthContext'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { authService } from '../services/authService'
import { sindicatoService } from '../services/sindicatoService'
import { configuracaoSistemaService } from '../services/configuracaoSistemaService'
import { toast } from 'react-toastify'
import CadastroPublico from '../components/auth/CadastroPublico'
import RecuperarSenhaForm from '../components/auth/RecuperarSenhaForm'
import { API_URL } from '../utils/constants'
import { useSindicato } from '../context/SindicatoContext'

const Login = () => {
  const [searchParams] = useSearchParams()
  const empresaIdConvite = searchParams.get('empresa_id')
  const emailConvite = searchParams.get('email')
  const [email, setEmail] = useState('')
  const [senha, setSenha] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [openCadastro, setOpenCadastro] = useState(false)
  const [openRecuperar, setOpenRecuperar] = useState(false)
  const [empresasDisponiveis, setEmpresasDisponiveis] = useState([])
  const [empresaSelecionada, setEmpresaSelecionada] = useState('')
  const [mostrarSeletorEmpresa, setMostrarSeletorEmpresa] = useState(false)
  const [modoSeletor, setModoSeletor] = useState('login_com_empresa')
  const [configSistema, setConfigSistema] = useState({
    titulo_sistema: 'ERP Sindicato',
    logomarca_login_path: null
  })
  const { login, resolveTipoUsuario } = useAuth()
  const { setEmpresaIdSelecionada } = useSindicato()
  const navigate = useNavigate()

  const abrirSeletorEmpresaParaMasterSeNecessario = async () => {
    try {
      const userData = await authService.getMe()
      const tipo = resolveTipoUsuario(userData)
      const isMaster = tipo === 'master' || userData?.is_master === true
      if (!isMaster) return false

      const empresas = await sindicatoService.listar()
      const list = Array.isArray(empresas) ? empresas : []
      if (list.length === 0) return false

      // Se já existe seleção válida salva, segue sem bloquear (sincroniza React — só localStorage deixa telas sem tenant).
      const saved = localStorage.getItem('empresaIdSelecionada')
      if (saved && list.some((e) => String(e.id) === String(saved))) {
        setEmpresaIdSelecionada(Number(saved))
        return false
      }

      // Se houver só uma empresa, seleciona automaticamente.
      if (list.length === 1) {
        const id = list[0].id
        setEmpresaIdSelecionada(id)
        return false
      }

      setEmpresasDisponiveis(list)
      setEmpresaSelecionada('')
      setModoSeletor('contexto_master')
      setMostrarSeletorEmpresa(true)
      return true
    } catch (err) {
      console.error('abrirSeletorEmpresaParaMasterSeNecessario:', err)
      const msg =
        err?.response?.data?.detail ||
        err?.message ||
        'Não foi possível validar empresas para o master. Verifique o token e o endpoint /sindicato/listar.'
      toast.error(typeof msg === 'string' ? msg : 'Erro ao carregar empresas (master)')
      return false
    }
  }

  // Carregar configurações globais do sistema
  useEffect(() => {
    const carregarConfigSistema = async () => {
      try {
        const config = await configuracaoSistemaService.obter()
        setConfigSistema({
          titulo_sistema: config.titulo_sistema || 'ERP Sindicato',
          logomarca_login_path: config.logomarca_login_path
        })
      } catch (error) {
        console.error('Erro ao carregar configurações do sistema:', error)
        // Manter valores padrão em caso de erro
      }
    }
    carregarConfigSistema()
  }, [])

  // Convite de cadastro — NÃO usar [searchParams] nas deps (novo objeto a cada render → loop infinito)
  React.useEffect(() => {
    if (!empresaIdConvite) return
    if (emailConvite) {
      setEmail(emailConvite)
    }
    setOpenCadastro(true)
  }, [empresaIdConvite, emailConvite])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      console.log('🚀 Iniciando processo de login...', { email })
      
      // Fazer login através do AuthContext
      const result = await login(email, senha)
      
      // Se requer seleção de empresa
      if (result.requires_empresa_selection && result.empresas) {
        setEmpresasDisponiveis(result.empresas)
        setMostrarSeletorEmpresa(true)
        setLoading(false)
        return
      }
      
      // Login bem-sucedido
      if (result && result.success) {
        const bloqueouParaSelecionarEmpresa = await abrirSeletorEmpresaParaMasterSeNecessario()
        if (bloqueouParaSelecionarEmpresa) {
          setLoading(false)
          return
        }
        console.log('✅ Login bem-sucedido, redirecionando...')
        setLoading(false)
        navigate('/')
      } else {
        const errorMsg = result?.error || 'Erro ao fazer login'
        console.error('❌ Erro no login:', errorMsg)
        setError(errorMsg)
        setLoading(false)
      }
    } catch (error) {
      console.error('❌ Erro inesperado no handleSubmit:', error)
      console.error('❌ Stack:', error.stack)
      const errorMsg = error.response?.data?.detail || error.message || 'Erro inesperado ao fazer login. Verifique se o backend está rodando.'
      setError(errorMsg)
      setLoading(false)
    }
  }

  const handleSelecionarEmpresa = async () => {
    if (!empresaSelecionada) {
      setError('Por favor, selecione uma empresa')
      return
    }

    setLoading(true)
    setError('')

    try {
      if (modoSeletor === 'contexto_master') {
        const id = Number(empresaSelecionada)
        setEmpresaIdSelecionada(id)
        setLoading(false)
        setMostrarSeletorEmpresa(false)
        window.dispatchEvent(new CustomEvent('empresaSelecionadaChanged', { detail: { empresaId: id } }))
        navigate('/')
        return
      }

      // Completar login com empresa selecionada
      const tokenResponse = await authService.loginComEmpresa(email, senha, parseInt(empresaSelecionada))
      
      if (tokenResponse.access_token) {
        const result = await login(email, senha, tokenResponse.access_token)
        if (result && result.success) {
          console.log('✅ Login com empresa bem-sucedido, redirecionando...')
          setLoading(false)
          setMostrarSeletorEmpresa(false)
          setModoSeletor('login_com_empresa')
          navigate('/')
        } else {
          const errorMsg = result?.error || 'Erro ao completar login'
          setError(errorMsg)
          setLoading(false)
        }
      }
    } catch (error) {
      console.error('❌ Erro ao completar login com empresa:', error)
      const errorMsg = error.response?.data?.detail || error.message || 'Erro ao completar login'
      setError(errorMsg)
      setLoading(false)
    }
  }

  return (
    <Container maxWidth="sm">
      <Box
        sx={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          minHeight: '100vh',
        }}
      >
        <Paper elevation={3} sx={{ p: 4, width: '100%' }}>
          {/* Logo do Login (se configurada) */}
          {configSistema.logomarca_login_path && (
            <Box sx={{ display: 'flex', justifyContent: 'center', mb: 3 }}>
              <Box
                component="img"
                src={`${API_URL.replace(/\/$/, '')}/configuracao-sistema/logo-login`}
                alt="Logo do Sistema"
                sx={{
                  maxWidth: 414, // 345 * 1.20
                  maxHeight: 208, // 173 * 1.20
                  width: '100%',
                  height: 'auto',
                  objectFit: 'contain',
                }}
                onError={(e) => {
                  console.error('Erro ao carregar logo:', e)
                  e.target.style.display = 'none'
                }}
              />
            </Box>
          )}
          
          <Typography variant="h4" component="h1" gutterBottom align="center">
            {configSistema.titulo_sistema}
          </Typography>
          <Typography variant="body1" color="text.secondary" align="center" sx={{ mb: 4 }}>
            Faça login para continuar
          </Typography>

          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}

          {mostrarSeletorEmpresa ? (
            <Box>
              <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
                Você possui acesso a múltiplas empresas. Selecione a empresa para continuar:
              </Typography>
              
              <FormControl fullWidth margin="normal">
                <InputLabel>Empresa *</InputLabel>
                <Select
                  value={empresaSelecionada}
                  onChange={(e) => setEmpresaSelecionada(e.target.value)}
                  label="Empresa *"
                  disabled={loading}
                  required
                >
                  {empresasDisponiveis.map((empresa) => (
                    <MenuItem key={empresa.id} value={empresa.id.toString()}>
                      {empresa.nome_fantasia || empresa.razao_social}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              <Box sx={{ display: 'flex', gap: 2, mt: 3 }}>
                <Button
                  variant="outlined"
                  fullWidth
                  onClick={() => {
                    setMostrarSeletorEmpresa(false)
                    setEmpresaSelecionada('')
                    setEmpresasDisponiveis([])
                    setModoSeletor('login_com_empresa')
                  }}
                  disabled={loading}
                >
                  Voltar
                </Button>
                <Button
                  variant="contained"
                  fullWidth
                  onClick={handleSelecionarEmpresa}
                  disabled={loading || !empresaSelecionada}
                >
                  {loading ? 'Entrando...' : 'Continuar'}
                </Button>
              </Box>
            </Box>
          ) : (
          <form onSubmit={handleSubmit}>
            <TextField
              fullWidth
              label="Email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              margin="normal"
              required
              autoComplete="email"
              autoFocus
            />
            <TextField
              fullWidth
              label="Senha"
              type="password"
              value={senha}
              onChange={(e) => setSenha(e.target.value)}
              margin="normal"
              required
              autoComplete="current-password"
            />
            <Box sx={{ display: 'flex', justifyContent: 'flex-end', mb: 2 }}>
              <Link
                component="button"
                type="button"
                variant="body2"
                onClick={() => setOpenRecuperar(true)}
                sx={{ cursor: 'pointer' }}
              >
                Esqueceu sua senha?
              </Link>
            </Box>
            <Button
              type="submit"
              fullWidth
              variant="contained"
              sx={{ mt: 2, mb: 2 }}
              disabled={loading}
            >
              {loading ? 'Entrando...' : 'Entrar'}
            </Button>
            <Button
              type="button"
              fullWidth
              variant="outlined"
              onClick={() => setOpenCadastro(true)}
              sx={{ mt: 1 }}
            >
              Criar novo usuário
            </Button>
          </form>
          )}
        </Paper>
      </Box>

      {/* Dialog de Cadastro */}
      <Dialog
        open={openCadastro}
        onClose={() => setOpenCadastro(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>Criar Novo Usuário</DialogTitle>
        <DialogContent>
          <CadastroPublico 
            onClose={() => {
              setOpenCadastro(false)
              // Limpar parâmetros da URL após fechar
              navigate('/login', { replace: true })
            }}
            empresaIdPreSelecionada={empresaIdConvite}
            emailPrePreenchido={emailConvite}
          />
        </DialogContent>
      </Dialog>

      {/* Dialog de Recuperação */}
      <Dialog
        open={openRecuperar}
        onClose={() => setOpenRecuperar(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>Recuperar Senha</DialogTitle>
        <DialogContent>
          <RecuperarSenhaForm onClose={() => setOpenRecuperar(false)} />
        </DialogContent>
      </Dialog>
    </Container>
  )
}

export default Login
