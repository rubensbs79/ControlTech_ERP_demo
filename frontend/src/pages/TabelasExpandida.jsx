import React, { useState, useEffect } from 'react'
import {
  Container,
  Paper,
  Tabs,
  Tab,
  Box,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Button,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Chip,
} from '@mui/material'
import { Add, Edit, Delete, Security } from '@mui/icons-material'
import { categoriaService } from '../services/categoriaService'
import { tipoDespesaService } from '../services/tipoDespesaService'
import { tipoUsuarioService } from '../services/tipoUsuarioService'
import { recursoService } from '../services/recursoService'
import classeService from '../services/classeService'
import { Loading } from '../components/common/Loading'
import { toast } from 'react-toastify'
import { useAuth } from '../context/AuthContext'
import GerenciarPermissoes from '../components/permissoes/GerenciarPermissoes'

const Tabelas = () => {
  const { isAdmin } = useAuth()
  const [tabValue, setTabValue] = useState(0)
  const [categorias, setCategorias] = useState([])
  const [tiposDespesa, setTiposDespesa] = useState([])
  const [tiposUsuario, setTiposUsuario] = useState([])
  const [recursos, setRecursos] = useState([])
  const [classes, setClasses] = useState([])
  const [loading, setLoading] = useState(true)
  const [openForm, setOpenForm] = useState(false)
  const [openPermissoes, setOpenPermissoes] = useState(false)
  const [itemEditando, setItemEditando] = useState(null)
  const [tipoEditandoPermissoes, setTipoEditandoPermissoes] = useState(null)
  const [formData, setFormData] = useState({ nome: '', descricao: '', ativo: true })
  const [tipoForm, setTipoForm] = useState('categoria')

  useEffect(() => {
    if (!isAdmin()) {
      return
    }
    carregarDados()
  }, [tabValue])

  const carregarDados = async () => {
    setLoading(true)
    try {
      if (tabValue === 0) {
        const data = await categoriaService.listarTodos()
        setCategorias(data)
      } else if (tabValue === 1) {
        const data = await tipoDespesaService.listarTodos()
        setTiposDespesa(data)
      } else if (tabValue === 2) {
        const data = await tipoUsuarioService.listar()
        setTiposUsuario(data)
      } else if (tabValue === 3) {
        const data = await recursoService.listar()
        setRecursos(data)
      } else if (tabValue === 4) {
        const data = await classeService.listarTodas()
        setClasses(data)
      }
    } catch (error) {
      toast.error('Erro ao carregar dados')
    } finally {
      setLoading(false)
    }
  }

  const handleNovo = () => {
    setItemEditando(null)
    if (tabValue === 0) {
      setFormData({ nome: '', descricao: '', ativo: true })
      setTipoForm('categoria')
    } else if (tabValue === 1) {
      setFormData({ nome: '', descricao: '', ativo: true })
      setTipoForm('tipoDespesa')
    } else if (tabValue === 2) {
      setFormData({ nome: '', descricao: '', ativo: true })
      setTipoForm('tipoUsuario')
    } else if (tabValue === 3) {
      setFormData({ codigo: '', nome: '', descricao: '', ativo: true })
      setTipoForm('recurso')
    } else if (tabValue === 4) {
      setFormData({ nome: '', descricao: '', ativo: true })
      setTipoForm('classe')
    }
    setOpenForm(true)
  }

  const handleEditar = (item) => {
    setItemEditando(item)
    if (tabValue === 0 || tabValue === 1 || tabValue === 2 || tabValue === 4) {
      setFormData({ nome: item.nome, descricao: item.descricao || '', ativo: item.ativo })
      setTipoForm(tabValue === 0 ? 'categoria' : tabValue === 1 ? 'tipoDespesa' : tabValue === 2 ? 'tipoUsuario' : 'classe')
    } else if (tabValue === 3) {
      setFormData({ codigo: item.codigo, nome: item.nome, descricao: item.descricao || '', ativo: item.ativo })
      setTipoForm('recurso')
    }
    setOpenForm(true)
  }

  const handleSalvar = async () => {
    try {
      if (tipoForm === 'categoria') {
        if (itemEditando) {
          await categoriaService.atualizar(itemEditando.id, formData)
          toast.success('Categoria atualizada com sucesso')
        } else {
          await categoriaService.criar(formData)
          toast.success('Categoria criada com sucesso')
        }
      } else if (tipoForm === 'tipoDespesa') {
        if (itemEditando) {
          await tipoDespesaService.atualizar(itemEditando.id, formData)
          toast.success('Tipo de despesa atualizado com sucesso')
        } else {
          await tipoDespesaService.criar(formData)
          toast.success('Tipo de despesa criado com sucesso')
        }
      } else if (tipoForm === 'tipoUsuario') {
        if (itemEditando) {
          await tipoUsuarioService.atualizar(itemEditando.id, formData)
          toast.success('Tipo de usuário atualizado com sucesso')
        } else {
          await tipoUsuarioService.criar(formData)
          toast.success('Tipo de usuário criado com sucesso')
        }
      } else if (tipoForm === 'recurso') {
        if (itemEditando) {
          await recursoService.atualizar(itemEditando.id, formData)
          toast.success('Recurso atualizado com sucesso')
        } else {
          await recursoService.criar(formData)
          toast.success('Recurso criado com sucesso')
        }
      } else if (tipoForm === 'classe') {
        if (itemEditando) {
          await classeService.atualizar(itemEditando.id, formData)
          toast.success('Classe atualizada com sucesso')
        } else {
          await classeService.criar(formData)
          toast.success('Classe criada com sucesso')
        }
      }
      setOpenForm(false)
      setItemEditando(null)
      carregarDados()
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao salvar')
    }
  }

  const handleDeletar = async (item) => {
    const nome = item.nome
    let tipo = ''
    let service = null
    
    if (tabValue === 0) {
      tipo = 'categoria'
      service = categoriaService
    } else if (tabValue === 1) {
      tipo = 'tipo de despesa'
      service = tipoDespesaService
    } else if (tabValue === 2) {
      tipo = 'tipo de usuário'
      service = tipoUsuarioService
    } else if (tabValue === 3) {
      tipo = 'recurso'
      service = recursoService
    } else if (tabValue === 4) {
      tipo = 'classe'
      service = classeService
    }
    
        if (window.confirm(`Deseja realmente excluir o ${tipo} "${nome}"?`)) {
      try {
        if (service === classeService) {
          await classeService.deletar(item.id)
        } else {
          await service.excluir(item.id)
        }
        toast.success(`${tipo} excluído com sucesso`)
        carregarDados()
      } catch (error) {
        toast.error(error.response?.data?.detail || 'Erro ao excluir')
      }
    }
  }

  const handleGerenciarPermissoes = (tipoUsuario) => {
    setTipoEditandoPermissoes(tipoUsuario)
    setOpenPermissoes(true)
  }

  const getTabelaData = () => {
    if (tabValue === 0) return categorias
    if (tabValue === 1) return tiposDespesa
    if (tabValue === 2) return tiposUsuario
    if (tabValue === 3) return recursos
    if (tabValue === 4) return classes
    return []
  }

  const getTabelaHeaders = () => {
    if (tabValue === 3) {
      return ['Código', 'Nome', 'Descrição', 'Status', 'Ações']
    }
    return ['Nome', 'Descrição', 'Status', 'Ações']
  }

  if (!isAdmin()) {
    return (
      <Container>
        <Typography variant="h4">Acesso Negado</Typography>
        <Typography>Você não tem permissão para acessar esta página.</Typography>
      </Container>
    )
  }

  if (loading) {
    return <Loading />
  }

  return (
    <>
      <Container maxWidth="xl">
        <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
          <Typography variant="h4">Tabelas</Typography>
        </Box>

        <Paper sx={{ mb: 3 }}>
          <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)}>
            <Tab label="Categorias de Contribuição" />
            <Tab label="Tipos de Despesa" />
            <Tab label="Tipos de Usuário" />
            <Tab label="Recursos" />
            <Tab label="Classes de Usuário" />
          </Tabs>
        </Paper>

        <Paper sx={{ p: 2, mb: 2 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Typography variant="h6">
              {tabValue === 0 && 'Categorias de Contribuição'}
              {tabValue === 1 && 'Tipos de Despesa'}
              {tabValue === 2 && 'Tipos de Usuário'}
              {tabValue === 3 && 'Recursos'}
              {tabValue === 4 && 'Classes de Usuário'}
            </Typography>
            <Button variant="contained" startIcon={<Add />} onClick={handleNovo}>
              Novo
            </Button>
          </Box>
        </Paper>

        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow>
                {getTabelaHeaders().map((header) => (
                  <TableCell key={header} align={header === 'Ações' ? 'right' : 'left'}>
                    {header}
                  </TableCell>
                ))}
              </TableRow>
            </TableHead>
            <TableBody>
              {getTabelaData().length === 0 ? (
                <TableRow>
                  <TableCell colSpan={getTabelaHeaders().length} align="center">
                    <Typography variant="body2" color="text.secondary">
                      Nenhum registro encontrado
                    </Typography>
                  </TableCell>
                </TableRow>
              ) : (
                getTabelaData().map((item) => (
                  <TableRow key={item.id}>
                    {tabValue === 3 && (
                      <>
                        <TableCell>{item.codigo}</TableCell>
                        <TableCell>{item.nome}</TableCell>
                        <TableCell>{item.descricao || '-'}</TableCell>
                        <TableCell>
                          <Chip
                            label={item.ativo ? 'Ativo' : 'Inativo'}
                            color={item.ativo ? 'success' : 'default'}
                            size="small"
                          />
                        </TableCell>
                      </>
                    )}
                    {tabValue !== 3 && (
                      <>
                        <TableCell>{item.nome}</TableCell>
                        <TableCell>{item.descricao || '-'}</TableCell>
                        <TableCell>
                          <Chip
                            label={item.ativo ? 'Ativo' : 'Inativo'}
                            color={item.ativo ? 'success' : 'default'}
                            size="small"
                          />
                        </TableCell>
                      </>
                    )}
                    <TableCell align="right">
                      {tabValue === 2 && (
                        <IconButton
                          size="small"
                          color="primary"
                          onClick={() => handleGerenciarPermissoes(item)}
                          title="Gerenciar Permissões"
                        >
                          <Security />
                        </IconButton>
                      )}
                      <IconButton size="small" onClick={() => handleEditar(item)}>
                        <Edit />
                      </IconButton>
                      <IconButton size="small" onClick={() => handleDeletar(item)}>
                        <Delete />
                      </IconButton>
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </TableContainer>
      </Container>

      <Dialog open={openForm} onClose={() => setOpenForm(false)} maxWidth="sm" fullWidth>
        <DialogTitle>
          {itemEditando
            ? `Editar ${tipoForm === 'categoria' ? 'Categoria' : tipoForm === 'tipoDespesa' ? 'Tipo de Despesa' : tipoForm === 'tipoUsuario' ? 'Tipo de Usuário' : tipoForm === 'recurso' ? 'Recurso' : 'Classe de Usuário'}`
            : `Novo ${tipoForm === 'categoria' ? 'Categoria' : tipoForm === 'tipoDespesa' ? 'Tipo de Despesa' : tipoForm === 'tipoUsuario' ? 'Tipo de Usuário' : tipoForm === 'recurso' ? 'Recurso' : 'Classe de Usuário'}`}
        </DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2 }}>
            {tipoForm === 'recurso' && (
              <TextField
                fullWidth
                label="Código"
                value={formData.codigo || ''}
                onChange={(e) => setFormData({ ...formData, codigo: e.target.value })}
                required
                sx={{ mb: 2 }}
                helperText="Código único do recurso (ex: usuarios, contribuicoes)"
              />
            )}
            <TextField
              fullWidth
              label="Nome"
              value={formData.nome || ''}
              onChange={(e) => setFormData({ ...formData, nome: e.target.value })}
              required
              sx={{ mb: 2 }}
            />
            <TextField
              fullWidth
              label="Descrição"
              multiline
              rows={3}
              value={formData.descricao || ''}
              onChange={(e) => setFormData({ ...formData, descricao: e.target.value })}
              sx={{ mb: 2 }}
            />
            {itemEditando && (
              <TextField
                fullWidth
                select
                label="Status"
                value={formData.ativo !== undefined ? (formData.ativo ? 'true' : 'false') : (itemEditando.ativo ? 'true' : 'false')}
                onChange={(e) => setFormData({ ...formData, ativo: e.target.value === 'true' })}
                SelectProps={{ native: true }}
                sx={{ mb: 2 }}
              >
                <option value="true">Ativo</option>
                <option value="false">Inativo</option>
              </TextField>
            )}
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenForm(false)}>Cancelar</Button>
          <Button variant="contained" onClick={handleSalvar}>
            Salvar
          </Button>
        </DialogActions>
      </Dialog>

      <GerenciarPermissoes
        tipoUsuario={tipoEditandoPermissoes}
        open={openPermissoes}
        onClose={() => {
          setOpenPermissoes(false)
          setTipoEditandoPermissoes(null)
        }}
        onSave={carregarDados}
      />
    </>
  )
}

export default Tabelas



