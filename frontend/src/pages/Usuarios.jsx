import React, { useState, useEffect } from 'react'
import {
  Container,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Button,
  IconButton,
  TextField,
  Box,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Typography,
  Chip,
  Tabs,
  Tab,
  Badge,
} from '@mui/material'
import { Add, Edit, Block, CheckCircle, Pending, Cancel, Email, Send, ContentCopy, Delete, PersonAdd } from '@mui/icons-material'
import { usuarioService } from '../services/usuarioService'
import { sindicatoService } from '../services/sindicatoService'
import { Loading } from '../components/common/Loading'
import { formatCPF, formatPhone } from '../utils/formatters'
import { toast } from 'react-toastify'
import UsuarioForm from '../components/usuarios/UsuarioForm'
import { useAuth } from '../context/AuthContext'
import { useSindicato } from '../context/SindicatoContext'

const Usuarios = () => {
  const { isMaster, user } = useAuth()
  const { empresaIdSelecionada } = useSindicato()
  
  const podeGerenciarUsuarios = () => {
    if (isMaster()) return true
    const tipo = user?.tipo_usuario || user?.tipo_usuario_str || ''
    return tipo === 'admin' // Apenas admin e master podem ativar/excluir usuários
  }
  const [usuarios, setUsuarios] = useState([])
  const [usuariosPendentes, setUsuariosPendentes] = useState([])
  const [loading, setLoading] = useState(true)
  const [openForm, setOpenForm] = useState(false)
  const [usuarioEditando, setUsuarioEditando] = useState(null)
  const [busca, setBusca] = useState('')
  const [tabValue, setTabValue] = useState(0)
  const [openDialogConvite, setOpenDialogConvite] = useState(false)
  const [emailConvite, setEmailConvite] = useState('')
  const [loadingConvite, setLoadingConvite] = useState(false)

  const carregarUsuarios = async () => {
    setLoading(true)
    try {
      const data = await usuarioService.listar(0, 100, busca || null)
      setUsuarios(data)
    } catch (error) {
      toast.error('Erro ao carregar usuários')
    } finally {
      setLoading(false)
    }
  }

  const carregarPendentes = async () => {
    try {
      const data = await usuarioService.listarPendentes()
      setUsuariosPendentes(data || [])
    } catch (error) {
      console.error('Erro ao carregar usuários pendentes:', error)
      const errorMsg = error.response?.data?.detail || 'Erro ao carregar usuários pendentes'
      toast.error(errorMsg)
      setUsuariosPendentes([])
    }
  }

  useEffect(() => {
    carregarUsuarios()
    carregarPendentes()
  }, [])

  const handleNovo = () => {
    setUsuarioEditando(null)
    setOpenForm(true)
  }

  const handleEditar = (usuario) => {
    setUsuarioEditando(usuario)
    setOpenForm(true)
  }

  const handleDesativar = async (id) => {
    if (window.confirm('Deseja realmente desativar este usuário?')) {
      try {
        await usuarioService.desativar(id)
        toast.success('Usuário desativado com sucesso')
        carregarUsuarios()
      } catch (error) {
        toast.error('Erro ao desativar usuário')
      }
    }
  }

  const handleAtivar = async (id) => {
    if (window.confirm('Deseja realmente ativar este usuário?')) {
      try {
        await usuarioService.ativar(id)
        toast.success('Usuário ativado com sucesso')
        carregarUsuarios()
      } catch (error) {
        toast.error(error.response?.data?.detail || 'Erro ao ativar usuário')
      }
    }
  }

  const handleExcluir = async (id, nome) => {
    const motivo = window.prompt(
      `Deseja realmente EXCLUIR permanentemente o usuário "${nome}"?\n\n` +
      `Esta ação não pode ser desfeita e será registrada no log do sistema.\n\n` +
      `Motivo da exclusão (opcional):`
    )
    
    if (motivo !== null) { // Usuário não cancelou
      try {
        await usuarioService.excluir(id, motivo || undefined)
        toast.success('Usuário excluído com sucesso')
        carregarUsuarios()
      } catch (error) {
        toast.error(error.response?.data?.detail || 'Erro ao excluir usuário')
      }
    }
  }

  const handleSalvar = () => {
    setOpenForm(false)
    carregarUsuarios()
    carregarPendentes()
  }

  const handleAprovar = async (id) => {
    if (window.confirm('Deseja aprovar este usuário? Um email será enviado informando a aprovação.')) {
      try {
        await usuarioService.aprovar(id)
        toast.success('Usuário aprovado com sucesso')
        carregarUsuarios()
        carregarPendentes()
      } catch (error) {
        toast.error(error.response?.data?.detail || 'Erro ao aprovar usuário')
      }
    }
  }

  const handleNegar = async (id, nome) => {
    if (window.confirm(`Deseja realmente negar o acesso do usuário "${nome}"? Esta ação não pode ser desfeita.`)) {
      try {
        await usuarioService.negar(id)
        toast.success('Acesso do usuário negado')
        carregarUsuarios()
        carregarPendentes()
      } catch (error) {
        toast.error(error.response?.data?.detail || 'Erro ao negar usuário')
      }
    }
  }

  const handleBuscar = () => {
    carregarUsuarios()
  }

  const handleEnviarResetSenha = async (usuario) => {
    if (window.confirm(`Deseja enviar email de recuperação de senha para ${usuario.email}?`)) {
      try {
        await usuarioService.enviarResetSenha(usuario.id)
        toast.success(`Email de recuperação de senha enviado para ${usuario.email}`)
      } catch (error) {
        const errorMsg = error.response?.data?.detail || 'Erro ao enviar email de recuperação de senha'
        toast.error(errorMsg)
      }
    }
  }

  const handleEnviarConvite = async () => {
    if (!emailConvite || !emailConvite.includes('@')) {
      toast.error('Por favor, informe um email válido')
      return
    }

    setLoadingConvite(true)
    try {
      const result = await usuarioService.enviarConviteCadastro(emailConvite)
      toast.success(result.message || `Convite enviado para ${emailConvite}`)
      setOpenDialogConvite(false)
      setEmailConvite('')
    } catch (error) {
      const errorMsg = error.response?.data?.detail || 'Erro ao enviar convite'
      toast.error(errorMsg)
    } finally {
      setLoadingConvite(false)
    }
  }

  const handleCopiarLinkConvite = async () => {
    try {
      // Obter empresa_id atual (mesma lógica do endpoint de enviar convite)
      let empresaId = null
      
      if (isMaster()) {
        // Se for master, usar empresa selecionada ou buscar a primeira
        empresaId = empresaIdSelecionada
        if (!empresaId) {
          // Buscar primeira empresa se não houver selecionada
          const empresas = await sindicatoService.listar()
          if (empresas && empresas.length > 0) {
            empresaId = empresas[0].id
          }
        }
      } else {
        // Se não for master, usar empresa_id do usuário logado
        empresaId = user?.empresa_id
      }

      if (!empresaId) {
        toast.error('Não foi possível determinar a empresa. Tente novamente.')
        return
      }

      // Construir URL do convite (sem email, apenas empresa_id)
      const baseUrl = window.location.origin
      const linkConvite = `${baseUrl}/login?empresa_id=${empresaId}`

      // Copiar para área de transferência
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(linkConvite)
        toast.success('Link do convite copiado para a área de transferência!')
      } else {
        // Fallback para navegadores antigos
        const textArea = document.createElement('textarea')
        textArea.value = linkConvite
        textArea.style.position = 'fixed'
        textArea.style.left = '-999999px'
        document.body.appendChild(textArea)
        textArea.select()
        document.execCommand('copy')
        document.body.removeChild(textArea)
        toast.success('Link do convite copiado para a área de transferência!')
      }
    } catch (error) {
      console.error('Erro ao copiar link:', error)
      toast.error('Erro ao copiar link do convite')
    }
  }

  if (loading) {
    return <Loading />
  }

  return (
    <>
      <Container maxWidth="xl">
        <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
          <Typography variant="h4">Usuários</Typography>
          <Box sx={{ display: 'flex', gap: 2 }}>
            {podeGerenciarUsuarios() && (
              <>
                <Button
                  variant="outlined"
                  startIcon={<ContentCopy />}
                  onClick={handleCopiarLinkConvite}
                >
                  Copiar Link do Convite
                </Button>
                <Button
                  variant="outlined"
                  startIcon={<Send />}
                  onClick={() => setOpenDialogConvite(true)}
                >
                  Enviar Convite
                </Button>
              </>
            )}
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={handleNovo}
            >
              Novo Usuário
            </Button>
          </Box>
        </Box>

        <Paper sx={{ mb: 2 }}>
          <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)}>
            <Tab label="Todos os Usuários" />
            <Tab
              label={
                <Badge badgeContent={usuariosPendentes.length} color="error">
                  Pendentes de Aprovação
                </Badge>
              }
            />
          </Tabs>
        </Paper>

        {tabValue === 0 && (
          <>
            <Paper sx={{ p: 2, mb: 2 }}>
              <Box sx={{ display: 'flex', gap: 2 }}>
                <TextField
                  fullWidth
                  label="Buscar"
                  value={busca}
                  onChange={(e) => setBusca(e.target.value)}
                  placeholder="Nome, CPF ou Email"
                />
                <Button variant="contained" onClick={handleBuscar}>
                  Buscar
                </Button>
              </Box>
            </Paper>

            <TableContainer component={Paper}>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Nome</TableCell>
                    <TableCell>CPF</TableCell>
                    <TableCell>Email</TableCell>
                    <TableCell>Telefone</TableCell>
                    <TableCell>Classe</TableCell>
                    <TableCell>Empresa</TableCell>
                    <TableCell>Tipo</TableCell>
                    <TableCell>Status</TableCell>
                    <TableCell align="right">Ações</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {usuarios.map((usuario) => (
                    <TableRow key={usuario.id}>
                      <TableCell>{usuario.nome}</TableCell>
                      <TableCell>{formatCPF(usuario.cpf)}</TableCell>
                      <TableCell>{usuario.email}</TableCell>
                      <TableCell>{formatPhone(usuario.telefone)}</TableCell>
                      <TableCell>
                        {usuario.classe ? usuario.classe.nome : '-'}
                      </TableCell>
                      <TableCell>
                        {usuario.empresa ? (usuario.empresa.nome_fantasia || usuario.empresa.razao_social) : '-'}
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={usuario.tipo_usuario === 'admin' ? 'Admin' : usuario.tipo_usuario === 'master' ? 'Master' : 'Comum'}
                          size="small"
                          color={usuario.tipo_usuario === 'admin' || usuario.tipo_usuario === 'master' ? 'primary' : 'default'}
                        />
                      </TableCell>
                      <TableCell>
                        {usuario.pendente_aprovacao ? (
                          <Chip
                            label="Pendente"
                            size="small"
                            color="warning"
                            icon={<Pending />}
                          />
                        ) : (
                          <Chip
                            label={usuario.ativo ? 'Ativo' : 'Inativo'}
                            size="small"
                            color={usuario.ativo ? 'success' : 'default'}
                          />
                        )}
                      </TableCell>
                      <TableCell align="right">
                        {usuario.pendente_aprovacao ? (
                          <>
                            <Button
                              size="small"
                              variant="contained"
                              color="success"
                              startIcon={<CheckCircle />}
                              onClick={() => handleAprovar(usuario.id)}
                              sx={{ mr: 1 }}
                            >
                              Aprovar
                            </Button>
                            <Button
                              size="small"
                              variant="contained"
                              color="error"
                              startIcon={<Cancel />}
                              onClick={() => handleNegar(usuario.id, usuario.nome)}
                              sx={{ mr: 1 }}
                            >
                              Negar
                            </Button>
                            <IconButton
                              size="small"
                              onClick={() => handleEditar(usuario)}
                              title="Editar usuário"
                            >
                              <Edit />
                            </IconButton>
                          </>
                        ) : (
                          <>
                            {podeGerenciarUsuarios() && (
                              <>
                                <IconButton
                                  size="small"
                                  onClick={() => handleEnviarResetSenha(usuario)}
                                  title="Enviar reset de senha"
                                  color="primary"
                                >
                                  <Email />
                                </IconButton>
                                {!usuario.ativo && (
                                  <IconButton
                                    size="small"
                                    onClick={() => handleAtivar(usuario.id)}
                                    title="Ativar usuário"
                                    color="success"
                                  >
                                    <PersonAdd />
                                  </IconButton>
                                )}
                                {usuario.ativo && (
                                  <IconButton
                                    size="small"
                                    onClick={() => handleDesativar(usuario.id)}
                                    title="Desativar usuário"
                                  >
                                    <Block />
                                  </IconButton>
                                )}
                                <IconButton
                                  size="small"
                                  onClick={() => handleExcluir(usuario.id, usuario.nome)}
                                  title="Excluir usuário permanentemente"
                                  color="error"
                                >
                                  <Delete />
                                </IconButton>
                              </>
                            )}
                            <IconButton
                              size="small"
                              onClick={() => handleEditar(usuario)}
                              title="Editar usuário"
                            >
                              <Edit />
                            </IconButton>
                          </>
                        )}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </>
        )}

        {tabValue === 1 && (
          <TableContainer component={Paper}>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Nome</TableCell>
                  <TableCell>CPF</TableCell>
                  <TableCell>Email</TableCell>
                  <TableCell>Telefone</TableCell>
                  <TableCell>Classe</TableCell>
                  <TableCell>Empresa</TableCell>
                  <TableCell>Data de Cadastro</TableCell>
                  <TableCell align="right">Ações</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                  {usuariosPendentes.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={8} align="center">
                      <Typography variant="body2" color="text.secondary">
                        Nenhum usuário pendente de aprovação
                      </Typography>
                    </TableCell>
                  </TableRow>
                ) : (
                  usuariosPendentes.map((usuario) => (
                    <TableRow key={usuario.id}>
                      <TableCell>{usuario.nome}</TableCell>
                      <TableCell>{formatCPF(usuario.cpf)}</TableCell>
                      <TableCell>{usuario.email}</TableCell>
                      <TableCell>{formatPhone(usuario.telefone)}</TableCell>
                      <TableCell>
                        {usuario.classe ? usuario.classe.nome : '-'}
                      </TableCell>
                      <TableCell>
                        {usuario.empresa ? (usuario.empresa.nome_fantasia || usuario.empresa.razao_social) : '-'}
                      </TableCell>
                      <TableCell>
                        {new Date(usuario.created_at).toLocaleDateString('pt-BR')}
                      </TableCell>
                      <TableCell align="right">
                        <Button
                          size="small"
                          variant="contained"
                          color="success"
                          startIcon={<CheckCircle />}
                          onClick={() => handleAprovar(usuario.id)}
                          sx={{ mr: 1 }}
                        >
                          Aprovar
                        </Button>
                        <Button
                          size="small"
                          variant="contained"
                          color="error"
                          startIcon={<Cancel />}
                          onClick={() => handleNegar(usuario.id, usuario.nome)}
                          sx={{ mr: 1 }}
                        >
                          Negar
                        </Button>
                        <IconButton
                          size="small"
                          onClick={() => handleEditar(usuario)}
                          title="Editar usuário"
                        >
                          <Edit />
                        </IconButton>
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </TableContainer>
        )}
      </Container>

      <Dialog 
        open={openForm}
        onClose={() => {
          setOpenForm(false)
          setUsuarioEditando(null)
        }}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          {usuarioEditando ? 'Editar Usuário' : 'Novo Usuário'}
        </DialogTitle>
        <DialogContent dividers>
          <Box sx={{ pt: 2 }}>
            <UsuarioForm
              key={usuarioEditando?.id || 'new'}
              usuario={usuarioEditando}
              onSalvar={handleSalvar}
              onCancelar={() => {
                setOpenForm(false)
                setUsuarioEditando(null)
              }}
            />
          </Box>
        </DialogContent>
      </Dialog>

      {/* Dialog para envio de convite */}
      <Dialog open={openDialogConvite} onClose={() => {
        setOpenDialogConvite(false)
        setEmailConvite('')
      }}>
        <DialogTitle>Enviar Convite de Cadastro</DialogTitle>
        <DialogContent>
          <Typography variant="body2" sx={{ mb: 2 }}>
            Digite o email do novo usuário que deseja convidar para se cadastrar no sistema.
            O convite será enviado com o vínculo à empresa atual.
          </Typography>
          <TextField
            autoFocus
            margin="dense"
            label="Email"
            type="email"
            fullWidth
            variant="outlined"
            value={emailConvite}
            onChange={(e) => setEmailConvite(e.target.value)}
            placeholder="exemplo@email.com"
            sx={{ mt: 2 }}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => {
            setOpenDialogConvite(false)
            setEmailConvite('')
          }}>
            Cancelar
          </Button>
          <Button
            onClick={handleEnviarConvite}
            variant="contained"
            disabled={loadingConvite || !emailConvite}
          >
            {loadingConvite ? 'Enviando...' : 'Enviar Convite'}
          </Button>
        </DialogActions>
      </Dialog>
    </>
  )
}

export default Usuarios

