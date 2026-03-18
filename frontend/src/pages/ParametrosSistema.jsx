import React, { useState, useEffect } from 'react'
import {
  Container,
  Paper,
  Box,
  Typography,
  TextField,
  Button,
  Grid,
  Divider,
  Alert,
  Switch,
  FormControlLabel,
  InputAdornment,
  Avatar,
} from '@mui/material'
import { Save, Settings as SettingsIcon, CloudUpload as CloudUploadIcon, Image as ImageIcon } from '@mui/icons-material'
import { toast } from 'react-toastify'
import { Loading } from '../components/common/Loading'
import { sindicatoService } from '../services/sindicatoService'
import { configuracaoSistemaService } from '../services/configuracaoSistemaService'
import { useSindicato } from '../context/SindicatoContext'
import { useAuth } from '../context/AuthContext'
import { API_URL, buildFileUrl } from '../utils/constants'

const ParametrosSistema = () => {
  const { carregarSindicato, atualizarSindicato, empresaIdSelecionada } = useSindicato()
  const { isMaster } = useAuth()
  const [loading, setLoading] = useState(true)
  const [salvando, setSalvando] = useState(false)
  const [logomarcaPreview, setLogomarcaPreview] = useState(null)
  const [logomarcaFile, setLogomarcaFile] = useState(null)
  const [logomarcaPath, setLogomarcaPath] = useState(null)
  const [uploadingLogo, setUploadingLogo] = useState(false)
  const [logomarcaSidebarPreview, setLogomarcaSidebarPreview] = useState(null)
  const [logomarcaSidebarFile, setLogomarcaSidebarFile] = useState(null)
  const [logomarcaSidebarPath, setLogomarcaSidebarPath] = useState(null)
  const [uploadingLogoSidebar, setUploadingLogoSidebar] = useState(false)
  // Estados para Configurações Globais (apenas master)
  const [configGlobal, setConfigGlobal] = useState({
    titulo_sistema: 'ERP Sindicato',
    logomarca_login_path: null,
    tempo_sessao_minutos: 5
  })
  const [logoLoginPreview, setLogoLoginPreview] = useState(null)
  const [logoLoginFile, setLogoLoginFile] = useState(null)
  const [logoLoginPath, setLogoLoginPath] = useState(null)
  const [uploadingLogoLogin, setUploadingLogoLogin] = useState(false)
  const [parametros, setParametros] = useState({
    // Nome do menu
    nome_menu_sindicato: 'Sindicato',
    nome_botao_contribuicoes: 'Contribuições',
    nome_botao_minhas_contribuicoes: 'Minhas Contribuições',
    
    // Configurações gerais
    nome_sistema: '',
    email_sistema: '',
    telefone_sistema: '',
    valor_contribuicao_sugerido: 0,
    
    // Informações de contato
    nome_desenvolvedor: '',
    email_contato: '',
    telefone_contato: '',
    
    // Configurações de upload
    tamanho_max_upload: 1, // MB
    
    // Configurações de segurança
    expiracao_token_minutos: 1440,
    tentativas_login_max: 5,
    bloquear_apos_tentativas: true,
    
    // Configurações de email SMTP
    email_smtp: '',
    senha_smtp: '',
    servidor_smtp: 'smtp.gmail.com',
    porta_smtp: 587,
    usar_tls: true,
    
    // Outras configurações
    manutencao: false,
    mensagem_manutencao: '',
    comprovante_obrigatorio: true,
  })

  const carregarParametros = async () => {
    setLoading(true)
    try {
      // Carregar dados do sindicato (se for master, usar empresa selecionada)
      const empresaId = isMaster() ? empresaIdSelecionada : null
      const sindicatoData = await sindicatoService.obter(empresaId)
      
      setParametros({
        nome_menu_sindicato: sindicatoData.nome_menu_sindicato || 'Sindicato',
        nome_botao_contribuicoes: sindicatoData.nome_botao_contribuicoes || 'Contribuições',
        nome_botao_minhas_contribuicoes: sindicatoData.nome_botao_minhas_contribuicoes || 'Minhas Contribuições',
        nome_sistema: sindicatoData.nome_sistema || sindicatoData.nome_fantasia || 'ERP Sindicato',
        email_sistema: sindicatoData.email || '',
        telefone_sistema: sindicatoData.telefone || '',
        valor_contribuicao_sugerido: sindicatoData.valor_contribuicao_sugerido || 0,
        tamanho_max_upload: 1,
        expiracao_token_minutos: 1440,
        tentativas_login_max: 5,
        bloquear_apos_tentativas: true,
        email_smtp: sindicatoData.email_smtp || '',
        senha_smtp: sindicatoData.senha_smtp || '',
        servidor_smtp: sindicatoData.servidor_smtp || 'smtp.gmail.com',
        porta_smtp: sindicatoData.porta_smtp || 587,
        usar_tls: sindicatoData.usar_tls !== false ? true : true,
        manutencao: false,
        mensagem_manutencao: '',
        nome_desenvolvedor: sindicatoData.nome_desenvolvedor || '',
        email_contato: sindicatoData.email_contato || '',
        telefone_contato: sindicatoData.telefone_contato || '',
        comprovante_obrigatorio: sindicatoData.comprovante_obrigatorio !== false,
      })
      
      // Carregar logomarca se existir
      if (sindicatoData.logomarca_path) {
        setLogomarcaPath(sindicatoData.logomarca_path)
        setLogomarcaPreview(buildFileUrl(sindicatoData.logomarca_path))
      }
      
      // Carregar logomarca do sidebar se existir
      if (sindicatoData.logomarca_sidebar_path) {
        setLogomarcaSidebarPath(sindicatoData.logomarca_sidebar_path)
        setLogomarcaSidebarPreview(buildFileUrl(sindicatoData.logomarca_sidebar_path))
      }
    } catch (error) {
      if (error.response?.status === 404) {
        // Sindicato não cadastrado - usar valores padrão
        setParametros({
          nome_menu_sindicato: 'Sindicato',
          nome_sistema: 'ERP Sindicato',
          email_sistema: '',
          telefone_sistema: '',
          valor_contribuicao_sugerido: 0,
          tamanho_max_upload: 1,
          expiracao_token_minutos: 1440,
          tentativas_login_max: 5,
          bloquear_apos_tentativas: true,
          email_smtp: '',
          senha_smtp: '',
          servidor_smtp: 'smtp.gmail.com',
          porta_smtp: 587,
          usar_tls: true,
          manutencao: false,
          mensagem_manutencao: '',
        })
      } else {
        toast.error('Erro ao carregar parâmetros do sistema')
      }
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    carregarParametros()
    carregarConfigGlobal()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [empresaIdSelecionada])
  
  const carregarConfigGlobal = async () => {
    if (!isMaster()) return
    
    try {
      const config = await configuracaoSistemaService.obter()
      setConfigGlobal({
        titulo_sistema: config.titulo_sistema || 'ERP Sindicato',
        logomarca_login_path: config.logomarca_login_path || null,
        tempo_sessao_minutos: config.tempo_sessao_minutos || 5
      })
      
      if (config.logomarca_login_path) {
        setLogoLoginPath(config.logomarca_login_path)
        setLogoLoginPreview(buildFileUrl(config.logomarca_login_path))
      }
    } catch (error) {
      console.error('Erro ao carregar configuração global:', error)
    }
  }

  const handleChange = (campo) => (e) => {
    const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value
    setParametros((prev) => ({
      ...prev,
      [campo]: value,
    }))
  }

  const handleSalvar = async () => {
    setSalvando(true)
    try {
      // Preparar dados para salvar no sindicato
      // Enviar apenas campos definidos, excluindo vazios
      const dadosSindicato = {}
      
      // Nome do menu
      if (parametros.nome_menu_sindicato && parametros.nome_menu_sindicato.trim()) {
        dadosSindicato.nome_menu_sindicato = parametros.nome_menu_sindicato.trim()
      }
      
      // Nome dos botões
      if (parametros.nome_botao_contribuicoes && parametros.nome_botao_contribuicoes.trim()) {
        dadosSindicato.nome_botao_contribuicoes = parametros.nome_botao_contribuicoes.trim()
      }
      
      if (parametros.nome_botao_minhas_contribuicoes && parametros.nome_botao_minhas_contribuicoes.trim()) {
        dadosSindicato.nome_botao_minhas_contribuicoes = parametros.nome_botao_minhas_contribuicoes.trim()
      }
      
      // Nome do sistema
      if (parametros.nome_sistema && parametros.nome_sistema.trim()) {
        dadosSindicato.nome_sistema = parametros.nome_sistema.trim()
      }
      
      // Valor sugerido
      if (parametros.valor_contribuicao_sugerido !== null && parametros.valor_contribuicao_sugerido !== undefined) {
        const valor = parseFloat(parametros.valor_contribuicao_sugerido)
        if (!isNaN(valor) && valor >= 0) {
          dadosSindicato.valor_contribuicao_sugerido = valor
        }
      }
      
      // Campos SMTP - enviar apenas se tiverem valor (não enviar strings vazias)
      if (parametros.email_smtp && parametros.email_smtp.trim()) {
        dadosSindicato.email_smtp = parametros.email_smtp.trim()
      }
      
      if (parametros.senha_smtp && parametros.senha_smtp.trim()) {
        dadosSindicato.senha_smtp = parametros.senha_smtp
      }
      
      // Servidor e porta sempre enviados com defaults do Gmail
      const servidor = (parametros.servidor_smtp && parametros.servidor_smtp.trim()) || 'smtp.gmail.com'
      if (servidor) {
        dadosSindicato.servidor_smtp = servidor
      }
      
      const porta = parseInt(parametros.porta_smtp)
      if (!isNaN(porta) && porta > 0) {
        dadosSindicato.porta_smtp = porta
      } else {
        dadosSindicato.porta_smtp = 587
      }
      
      dadosSindicato.usar_tls = parametros.usar_tls !== false
      
      // Campos de contato
      if (parametros.nome_desenvolvedor && parametros.nome_desenvolvedor.trim()) {
        dadosSindicato.nome_desenvolvedor = parametros.nome_desenvolvedor.trim()
      }
      
      if (parametros.email_contato && parametros.email_contato.trim()) {
        dadosSindicato.email_contato = parametros.email_contato.trim()
      }
      
      if (parametros.telefone_contato && parametros.telefone_contato.trim()) {
        dadosSindicato.telefone_contato = parametros.telefone_contato.trim()
      }
      
      // Comprovante obrigatório
      dadosSindicato.comprovante_obrigatorio = parametros.comprovante_obrigatorio !== false

      // Salvar no sindicato (campos que existem no modelo)
      // Se for master, enviar empresa_id selecionada
      const empresaId = isMaster() ? empresaIdSelecionada : null
      const sindicatoAtualizado = await sindicatoService.atualizar(dadosSindicato, empresaId)
      
      // Atualizar contexto
      atualizarSindicato(sindicatoAtualizado)
      await carregarSindicato()
      
      // Recarregar parâmetros para garantir que tudo está atualizado
      await carregarParametros()
      
      toast.success('Parâmetros do sistema salvos com sucesso!')
    } catch (error) {
      const errorMsg = error.response?.data?.detail || 'Erro ao salvar parâmetros do sistema'
      toast.error(errorMsg)
      console.error('Erro ao salvar parâmetros:', error)
      console.error('Dados enviados:', error.config?.data)
    } finally {
      setSalvando(false)
    }
  }

  if (loading) {
    return <Loading />
  }

  return (
    <Container maxWidth="lg">
      <Box sx={{ mb: 4 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
          <SettingsIcon sx={{ fontSize: 32, color: '#1976D2' }} />
          <Typography variant="h4">Parâmetros do Sistema</Typography>
        </Box>
        <Typography variant="body2" color="text.secondary">
          Configure as opções e configurações gerais do sistema
        </Typography>
      </Box>

      <Alert severity="info" sx={{ mb: 3 }}>
        Esta seção permite configurar parâmetros gerais do sistema. As alterações afetam todo o sistema e exigem cuidado ao serem modificadas.
      </Alert>

      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom sx={{ mb: 2 }}>
          Configurações de Interface
        </Typography>
        <Divider sx={{ mb: 3 }} />
        
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Nome do Menu (como aparece no sistema)"
              value={parametros.nome_menu_sindicato}
              onChange={handleChange('nome_menu_sindicato')}
              variant="outlined"
              helperText="Nome personalizado para aparecer no menu lateral"
              placeholder="Sindicato"
            />
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Nome do Sistema"
              value={parametros.nome_sistema}
              onChange={handleChange('nome_sistema')}
              variant="outlined"
              helperText="Nome exibido no sistema"
            />
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Nome do Botão Contribuições"
              value={parametros.nome_botao_contribuicoes}
              onChange={handleChange('nome_botao_contribuicoes')}
              variant="outlined"
              helperText="Nome personalizado para o botão de Contribuições no menu"
              placeholder="Contribuições"
            />
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Nome do Botão Minhas Contribuições"
              value={parametros.nome_botao_minhas_contribuicoes}
              onChange={handleChange('nome_botao_minhas_contribuicoes')}
              variant="outlined"
              helperText="Nome personalizado para o botão de Minhas Contribuições no menu"
              placeholder="Minhas Contribuições"
            />
          </Grid>
        </Grid>
        
        <Grid container spacing={3} sx={{ mt: 1 }}>
          <Grid item xs={12}>
            <Typography variant="subtitle1" gutterBottom>
              Logomarca do Sistema
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
              Faça upload da logomarca que será exibida no topo da barra de menu (apenas arquivos JPG, máximo 2MB)
            </Typography>
            
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
              {logomarcaPreview && (
                <Avatar
                  src={logomarcaPreview}
                  alt="Logomarca"
                  sx={{ width: 100, height: 100, border: '1px solid #ddd' }}
                  variant="square"
                />
              )}
              
              <Box>
                <input
                  accept="image/jpeg,image/jpg"
                  style={{ display: 'none' }}
                  id="logomarca-upload"
                  type="file"
                  onChange={(e) => {
                    const file = e.target.files[0]
                    if (file) {
                      // Validar tipo
                      if (!file.type.startsWith('image/jpeg') && !file.type.startsWith('image/jpg')) {
                        toast.error('Apenas arquivos JPG são permitidos')
                        return
                      }
                      
                      // Validar tamanho (2MB)
                      if (file.size > 2 * 1024 * 1024) {
                        toast.error('Arquivo muito grande. Tamanho máximo: 2MB')
                        return
                      }
                      
                      setLogomarcaFile(file)
                      const reader = new FileReader()
                      reader.onloadend = () => {
                        setLogomarcaPreview(reader.result)
                      }
                      reader.readAsDataURL(file)
                    }
                  }}
                />
                <label htmlFor="logomarca-upload">
                  <Button
                    variant="outlined"
                    component="span"
                    startIcon={<CloudUploadIcon />}
                    disabled={uploadingLogo}
                  >
                    {logomarcaPreview ? 'Alterar Logomarca' : 'Selecionar Logomarca'}
                  </Button>
                </label>
                
                {logomarcaPreview && (
                  <Button
                    variant="outlined"
                    color="error"
                    onClick={() => {
                      setLogomarcaPreview(null)
                      setLogomarcaFile(null)
                      setLogomarcaPath(null)
                    }}
                    sx={{ ml: 1 }}
                    disabled={uploadingLogo}
                  >
                    Remover
                  </Button>
                )}
              </Box>
            </Box>
            
            {(logomarcaFile || logomarcaPath) && (
              <Button
                variant="contained"
                startIcon={<ImageIcon />}
                onClick={async () => {
                  if (!logomarcaFile) {
                    toast.info('Selecione uma nova logomarca para fazer upload')
                    return
                  }
                  
                  setUploadingLogo(true)
                  try {
                    // Se for master, enviar empresa_id selecionada
                    const empresaId = isMaster() ? empresaIdSelecionada : null
                    const data = await sindicatoService.uploadLogomarca(logomarcaFile, empresaId)
                    setLogomarcaPath(data.logomarca_path)
                    setLogomarcaPreview(buildFileUrl(data.logomarca_path))
                    setLogomarcaFile(null)
                    atualizarSindicato(data)
                    await carregarSindicato(empresaId)
                    toast.success('Logomarca enviada com sucesso!')
                  } catch (error) {
                    toast.error(error.response?.data?.detail || 'Erro ao fazer upload da logomarca')
                  } finally {
                    setUploadingLogo(false)
                  }
                }}
                disabled={uploadingLogo || !logomarcaFile}
              >
                {uploadingLogo ? 'Enviando...' : 'Salvar Logomarca'}
              </Button>
            )}
          </Grid>
        </Grid>

        {/* Configurações Globais (Apenas Master) */}
        {isMaster() && (
          <>
            <Divider sx={{ my: 4 }} />
            <Typography variant="h6" gutterBottom sx={{ mb: 3, color: '#1976D2' }}>
              Configurações Globais do Sistema
            </Typography>
            <Alert severity="info" sx={{ mb: 3 }}>
              Estas configurações são globais e aplicam-se a todo o sistema, não estão vinculadas a nenhuma empresa específica.
            </Alert>

            <Grid container spacing={3} sx={{ mt: 1 }}>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Título do Sistema"
                  value={configGlobal.titulo_sistema}
                  onChange={(e) => setConfigGlobal({ ...configGlobal, titulo_sistema: e.target.value })}
                  variant="outlined"
                  helperText="Título exibido na tela de login"
                  placeholder="ERP Sindicato"
                />
                <Button
                  variant="contained"
                  startIcon={<Save />}
                  onClick={async () => {
                    try {
                      await configuracaoSistemaService.atualizar({
                        titulo_sistema: configGlobal.titulo_sistema
                      })
                      toast.success('Título do sistema atualizado com sucesso!')
                    } catch (error) {
                      toast.error(error.response?.data?.detail || 'Erro ao atualizar título')
                    }
                  }}
                  sx={{ mt: 2 }}
                >
                  Salvar Título
                </Button>
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Tempo de Sessão (minutos)"
                  type="number"
                  value={configGlobal.tempo_sessao_minutos}
                  onChange={(e) => {
                    const value = parseInt(e.target.value) || 5
                    setConfigGlobal({ ...configGlobal, tempo_sessao_minutos: value })
                  }}
                  variant="outlined"
                  inputProps={{ min: 1, max: 60 }}
                  helperText="Tempo de inatividade antes de desconectar (1-60 minutos)"
                />
                <Button
                  variant="contained"
                  startIcon={<Save />}
                  onClick={async () => {
                    try {
                      await configuracaoSistemaService.atualizar({
                        tempo_sessao_minutos: configGlobal.tempo_sessao_minutos
                      })
                      toast.success('Tempo de sessão atualizado com sucesso!')
                    } catch (error) {
                      toast.error(error.response?.data?.detail || 'Erro ao atualizar tempo de sessão')
                    }
                  }}
                  sx={{ mt: 2 }}
                >
                  Salvar Tempo de Sessão
                </Button>
              </Grid>
            </Grid>

            <Grid container spacing={3} sx={{ mt: 2 }}>
              <Grid item xs={12}>
                <Typography variant="subtitle1" gutterBottom>
                  Logo Geral (Tela de Login)
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  Faça upload da logomarca que será exibida na tela de login (apenas arquivos JPG, máximo 2MB, recomendado: 300px largura x 150px altura)
                </Typography>
                
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
                  {logoLoginPreview && (
                    <Avatar
                      src={logoLoginPreview}
                      alt="Logo Login"
                      sx={{ width: 300, height: 150, border: '1px solid #ddd', maxWidth: '100%' }}
                      variant="square"
                    />
                  )}
                  
                  <Box>
                    <input
                      accept="image/jpeg,image/jpg"
                      style={{ display: 'none' }}
                      id="logo-login-upload"
                      type="file"
                      onChange={(e) => {
                        const file = e.target.files[0]
                        if (file) {
                          // Validar tipo
                          if (!file.type.startsWith('image/jpeg') && !file.type.startsWith('image/jpg')) {
                            toast.error('Apenas arquivos JPG são permitidos')
                            return
                          }
                          
                          // Validar tamanho (2MB)
                          if (file.size > 2 * 1024 * 1024) {
                            toast.error('Arquivo muito grande. Tamanho máximo: 2MB')
                            return
                          }
                          
                          setLogoLoginFile(file)
                          const reader = new FileReader()
                          reader.onloadend = () => {
                            setLogoLoginPreview(reader.result)
                          }
                          reader.readAsDataURL(file)
                        }
                      }}
                    />
                    <label htmlFor="logo-login-upload">
                      <Button
                        variant="outlined"
                        component="span"
                        startIcon={<CloudUploadIcon />}
                        disabled={uploadingLogoLogin}
                      >
                        {logoLoginPreview ? 'Alterar Logo' : 'Selecionar Logo'}
                      </Button>
                    </label>
                    
                    {logoLoginPreview && (
                      <Button
                        variant="outlined"
                        color="error"
                        onClick={() => {
                          setLogoLoginPreview(null)
                          setLogoLoginFile(null)
                          setLogoLoginPath(null)
                        }}
                        sx={{ ml: 1 }}
                        disabled={uploadingLogoLogin}
                      >
                        Remover
                      </Button>
                    )}
                  </Box>
                </Box>
                
                {(logoLoginFile || logoLoginPath) && (
                  <Button
                    variant="contained"
                    startIcon={<ImageIcon />}
                    onClick={async () => {
                      if (!logoLoginFile) {
                        toast.info('Selecione uma nova logo para fazer upload')
                        return
                      }
                      
                      setUploadingLogoLogin(true)
                      try {
                        const data = await configuracaoSistemaService.uploadLogoLogin(logoLoginFile)
                        setLogoLoginPath(data.logomarca_login_path)
                        setLogoLoginPreview(buildFileUrl(data.logomarca_login_path))
                        setLogoLoginFile(null)
                        setConfigGlobal({ ...configGlobal, logomarca_login_path: data.logomarca_login_path })
                        toast.success('Logo do login enviada com sucesso!')
                      } catch (error) {
                        toast.error(error.response?.data?.detail || 'Erro ao fazer upload da logo')
                      } finally {
                        setUploadingLogoLogin(false)
                      }
                    }}
                    disabled={uploadingLogoLogin || !logoLoginFile}
                  >
                    {uploadingLogoLogin ? 'Enviando...' : 'Salvar Logo do Login'}
                  </Button>
                )}
              </Grid>
            </Grid>
          </>
        )}
        
        <Grid container spacing={3} sx={{ mt: 2 }}>
          <Grid item xs={12}>
            <Typography variant="subtitle1" gutterBottom>
              Logomarca do Sidebar (Barra de Menu Lateral)
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
              Faça upload da logomarca que será exibida acima do primeiro botão do menu lateral (apenas arquivos JPG, máximo 2MB)
            </Typography>
            
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
              {logomarcaSidebarPreview && (
                <Avatar
                  src={logomarcaSidebarPreview}
                  alt="Logomarca Sidebar"
                  sx={{ width: 150, height: 150, border: '1px solid #ddd' }}
                  variant="square"
                />
              )}
              
              <Box>
                <input
                  accept="image/jpeg,image/jpg"
                  style={{ display: 'none' }}
                  id="logomarca-sidebar-upload"
                  type="file"
                  onChange={(e) => {
                    const file = e.target.files[0]
                    if (file) {
                      // Validar tipo
                      if (!file.type.startsWith('image/jpeg') && !file.type.startsWith('image/jpg')) {
                        toast.error('Apenas arquivos JPG são permitidos')
                        return
                      }
                      
                      // Validar tamanho (2MB)
                      if (file.size > 2 * 1024 * 1024) {
                        toast.error('Arquivo muito grande. Tamanho máximo: 2MB')
                        return
                      }
                      
                      setLogomarcaSidebarFile(file)
                      const reader = new FileReader()
                      reader.onloadend = () => {
                        setLogomarcaSidebarPreview(reader.result)
                      }
                      reader.readAsDataURL(file)
                    }
                  }}
                />
                <label htmlFor="logomarca-sidebar-upload">
                  <Button
                    variant="outlined"
                    component="span"
                    startIcon={<CloudUploadIcon />}
                    disabled={uploadingLogoSidebar}
                  >
                    {logomarcaSidebarPreview ? 'Alterar Logomarca' : 'Selecionar Logomarca'}
                  </Button>
                </label>
                
                {logomarcaSidebarPreview && (
                  <Button
                    variant="outlined"
                    color="error"
                    onClick={() => {
                      setLogomarcaSidebarPreview(null)
                      setLogomarcaSidebarFile(null)
                      setLogomarcaSidebarPath(null)
                    }}
                    sx={{ ml: 1 }}
                    disabled={uploadingLogoSidebar}
                  >
                    Remover
                  </Button>
                )}
              </Box>
            </Box>
            
            {(logomarcaSidebarFile || logomarcaSidebarPath) && (
              <Button
                variant="contained"
                startIcon={<ImageIcon />}
                onClick={async () => {
                  if (!logomarcaSidebarFile) {
                    toast.info('Selecione uma nova logomarca para fazer upload')
                    return
                  }
                  
                  setUploadingLogoSidebar(true)
                  try {
                    // Se for master, enviar empresa_id selecionada
                    const empresaId = isMaster() ? empresaIdSelecionada : null
                    const data = await sindicatoService.uploadLogomarcaSidebar(logomarcaSidebarFile, empresaId)
                    setLogomarcaSidebarPath(data.logomarca_sidebar_path)
                    setLogomarcaSidebarPreview(buildFileUrl(data.logomarca_sidebar_path))
                    setLogomarcaSidebarFile(null)
                    atualizarSindicato(data)
                    await carregarSindicato(empresaId)
                    toast.success('Logomarca do sidebar enviada com sucesso!')
                  } catch (error) {
                    toast.error(error.response?.data?.detail || 'Erro ao fazer upload da logomarca do sidebar')
                  } finally {
                    setUploadingLogoSidebar(false)
                  }
                }}
                disabled={uploadingLogoSidebar || !logomarcaSidebarFile}
              >
                {uploadingLogoSidebar ? 'Enviando...' : 'Salvar Logomarca do Sidebar'}
              </Button>
            )}
          </Grid>
        </Grid>
        
        <Grid container spacing={3} sx={{ mt: 2 }}>
          <Grid item xs={12}>
            <Typography variant="subtitle1" gutterBottom>
              Informações de Contato
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
              Informações que serão exibidas ao clicar na logomarca no topo do sistema
            </Typography>
          </Grid>
          
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Nome do Desenvolvedor"
              value={parametros.nome_desenvolvedor}
              onChange={handleChange('nome_desenvolvedor')}
              variant="outlined"
              helperText="Nome do desenvolvedor/suporte do sistema"
            />
          </Grid>
          
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Email de Contato"
              type="email"
              value={parametros.email_contato}
              onChange={handleChange('email_contato')}
              variant="outlined"
              helperText="Email para contato/suporte"
            />
          </Grid>
          
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Telefone de Contato"
              value={parametros.telefone_contato}
              onChange={handleChange('telefone_contato')}
              variant="outlined"
              helperText="Telefone para contato/suporte"
            />
          </Grid>
        </Grid>
      </Paper>

      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom sx={{ mb: 2 }}>
          Configurações Gerais
        </Typography>
        <Divider sx={{ mb: 3 }} />
        
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Email do Sistema"
              type="email"
              value={parametros.email_sistema}
              onChange={handleChange('email_sistema')}
              variant="outlined"
            />
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Telefone do Sistema"
              value={parametros.telefone_sistema}
              onChange={handleChange('telefone_sistema')}
              variant="outlined"
            />
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Valor Sugerido de Contribuição"
              type="number"
              value={parametros.valor_contribuicao_sugerido}
              onChange={handleChange('valor_contribuicao_sugerido')}
              variant="outlined"
              InputProps={{
                startAdornment: <InputAdornment position="start">R$</InputAdornment>,
              }}
              inputProps={{
                step: '0.01',
                min: '0',
              }}
              helperText="Valor sugerido para novas contribuições"
            />
          </Grid>
          <Grid item xs={12}>
            <FormControlLabel
              control={
                <Switch
                  checked={parametros.comprovante_obrigatorio}
                  onChange={(e) => {
                    setParametros((prev) => ({
                      ...prev,
                      comprovante_obrigatorio: e.target.checked,
                    }))
                  }}
                />
              }
              label="Comprovante obrigatório nas contribuições"
            />
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
              Quando ativado, o comprovante é obrigatório ao cadastrar uma contribuição. Quando desativado, o comprovante é opcional.
            </Typography>
          </Grid>
        </Grid>
      </Paper>

      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom sx={{ mb: 2 }}>
          Configurações de Upload
        </Typography>
        <Divider sx={{ mb: 3 }} />
        
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Tamanho Máximo de Upload (MB)"
              type="number"
              value={parametros.tamanho_max_upload}
              onChange={handleChange('tamanho_max_upload')}
              variant="outlined"
              inputProps={{ min: 1, max: 10 }}
              helperText="Tamanho máximo permitido para upload de arquivos"
            />
          </Grid>
        </Grid>
      </Paper>

      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom sx={{ mb: 2 }}>
          Configurações de Segurança
        </Typography>
        <Divider sx={{ mb: 3 }} />
        
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Expiração do Token (minutos)"
              type="number"
              value={parametros.expiracao_token_minutos}
              onChange={handleChange('expiracao_token_minutos')}
              variant="outlined"
              inputProps={{ min: 30 }}
              helperText="Tempo de expiração do token de autenticação"
            />
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Máximo de Tentativas de Login"
              type="number"
              value={parametros.tentativas_login_max}
              onChange={handleChange('tentativas_login_max')}
              variant="outlined"
              inputProps={{ min: 3, max: 10 }}
              helperText="Número máximo de tentativas de login antes de bloquear"
            />
          </Grid>
          <Grid item xs={12}>
            <FormControlLabel
              control={
                <Switch
                  checked={parametros.bloquear_apos_tentativas}
                  onChange={handleChange('bloquear_apos_tentativas')}
                />
              }
              label="Bloquear usuário após exceder tentativas de login"
            />
          </Grid>
        </Grid>
      </Paper>

      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom sx={{ mb: 2 }}>
          Configurações de Email (SMTP)
        </Typography>
        <Divider sx={{ mb: 3 }} />
        
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Email SMTP"
              type="email"
              value={parametros.email_smtp}
              onChange={handleChange('email_smtp')}
              variant="outlined"
              placeholder="email@gmail.com"
              helperText="Email Gmail para envio de mensagens"
            />
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Senha SMTP"
              type="password"
              value={parametros.senha_smtp}
              onChange={handleChange('senha_smtp')}
              variant="outlined"
              helperText="Senha do Gmail ou app password (recomendado)"
            />
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Servidor SMTP"
              value={parametros.servidor_smtp || 'smtp.gmail.com'}
              onChange={handleChange('servidor_smtp')}
              variant="outlined"
              placeholder="smtp.gmail.com"
              helperText="Servidor SMTP padrão do Gmail"
            />
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Porta SMTP"
              type="number"
              value={parametros.porta_smtp || 587}
              onChange={handleChange('porta_smtp')}
              variant="outlined"
              inputProps={{ min: 1, max: 65535 }}
              helperText="Porta padrão do Gmail: 587"
            />
          </Grid>
          <Grid item xs={12}>
            <FormControlLabel
              control={
                <Switch
                  checked={parametros.usar_tls}
                  onChange={handleChange('usar_tls')}
                />
              }
              label="Usar TLS/SSL"
            />
          </Grid>
        </Grid>
      </Paper>

      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom sx={{ mb: 2 }}>
          Modo de Manutenção
        </Typography>
        <Divider sx={{ mb: 3 }} />
        
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <FormControlLabel
              control={
                <Switch
                  checked={parametros.manutencao}
                  onChange={handleChange('manutencao')}
                />
              }
              label="Ativar modo de manutenção"
            />
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1, mb: 2 }}>
              Quando ativado, apenas administradores poderão acessar o sistema
            </Typography>
          </Grid>
          {parametros.manutencao && (
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Mensagem de Manutenção"
                multiline
                rows={3}
                value={parametros.mensagem_manutencao}
                onChange={handleChange('mensagem_manutencao')}
                variant="outlined"
                placeholder="O sistema está em manutenção. Voltaremos em breve."
              />
            </Grid>
          )}
        </Grid>
      </Paper>

      <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2, mb: 3 }}>
        <Button
          variant="contained"
          startIcon={<Save />}
          onClick={handleSalvar}
          disabled={salvando}
          size="large"
        >
          {salvando ? 'Salvando...' : 'Salvar Parâmetros'}
        </Button>
      </Box>
    </Container>
  )
}

export default ParametrosSistema
