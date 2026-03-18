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
  TextField,
  Chip,
} from '@mui/material'
import { Add, Edit, Delete } from '@mui/icons-material'
import { categoriaService } from '../services/categoriaService'
import { tipoDespesaService } from '../services/tipoDespesaService'
import { Loading } from '../components/common/Loading'
import { toast } from 'react-toastify'
import { useAuth } from '../context/AuthContext'

const Tabelas = () => {
  const { isAdmin } = useAuth()
  const [tabValue, setTabValue] = useState(0)
  const [categorias, setCategorias] = useState([])
  const [tiposDespesa, setTiposDespesa] = useState([])
  const [loading, setLoading] = useState(true)
  const [openForm, setOpenForm] = useState(false)
  const [itemEditando, setItemEditando] = useState(null)
  const [formData, setFormData] = useState({ nome: '', descricao: '', ativo: true })
  const [tipoForm, setTipoForm] = useState('categoria') // 'categoria' ou 'tipoDespesa'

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
      } else {
        const data = await tipoDespesaService.listarTodos()
        setTiposDespesa(data)
      }
    } catch (error) {
      toast.error('Erro ao carregar dados')
    } finally {
      setLoading(false)
    }
  }

  const handleNovo = () => {
    setItemEditando(null)
    setFormData({ nome: '', descricao: '', ativo: true })
    setTipoForm(tabValue === 0 ? 'categoria' : 'tipoDespesa')
    setOpenForm(true)
  }

  const handleEditar = (item) => {
    setItemEditando(item)
    setFormData({ nome: item.nome, descricao: item.descricao || '', ativo: item.ativo })
    setTipoForm(tabValue === 0 ? 'categoria' : 'tipoDespesa')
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
      } else {
        if (itemEditando) {
          await tipoDespesaService.atualizar(itemEditando.id, formData)
          toast.success('Tipo de despesa atualizado com sucesso')
        } else {
          await tipoDespesaService.criar(formData)
          toast.success('Tipo de despesa criado com sucesso')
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
    const tipo = tabValue === 0 ? 'categoria' : 'tipo de despesa'
    
    if (window.confirm(`Deseja realmente excluir a ${tipo} "${nome}"?`)) {
      try {
        if (tabValue === 0) {
          await categoriaService.excluir(item.id)
        } else {
          await tipoDespesaService.excluir(item.id)
        }
        toast.success(`${tipo} excluída com sucesso`)
        carregarDados()
      } catch (error) {
        toast.error(error.response?.data?.detail || 'Erro ao excluir')
      }
    }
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
          </Tabs>
        </Paper>

        <Paper sx={{ p: 2, mb: 2 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Typography variant="h6">
              {tabValue === 0 ? 'Categorias de Contribuição' : 'Tipos de Despesa'}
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
                <TableCell>Nome</TableCell>
                <TableCell>Descrição</TableCell>
                <TableCell>Status</TableCell>
                <TableCell align="right">Ações</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {(tabValue === 0 ? categorias : tiposDespesa).map((item) => (
                <TableRow key={item.id}>
                  <TableCell>{item.nome}</TableCell>
                  <TableCell>{item.descricao || '-'}</TableCell>
                  <TableCell>
                    <Chip
                      label={item.ativo ? 'Ativo' : 'Inativo'}
                      color={item.ativo ? 'success' : 'default'}
                      size="small"
                    />
                  </TableCell>
                  <TableCell align="right">
                    <IconButton size="small" onClick={() => handleEditar(item)}>
                      <Edit />
                    </IconButton>
                    <IconButton size="small" onClick={() => handleDeletar(item)}>
                      <Delete />
                    </IconButton>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Container>

      <Dialog open={openForm} onClose={() => setOpenForm(false)} maxWidth="sm" fullWidth>
        <DialogTitle>
          {itemEditando
            ? `Editar ${tipoForm === 'categoria' ? 'Categoria' : 'Tipo de Despesa'}`
            : `Novo ${tipoForm === 'categoria' ? 'Categoria' : 'Tipo de Despesa'}`}
        </DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2 }}>
            <TextField
              fullWidth
              label="Nome"
              value={formData.nome}
              onChange={(e) => setFormData({ ...formData, nome: e.target.value })}
              required
              sx={{ mb: 2 }}
            />
            <TextField
              fullWidth
              label="Descrição"
              multiline
              rows={3}
              value={formData.descricao}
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
            <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end', mt: 2 }}>
              <Button onClick={() => setOpenForm(false)}>Cancelar</Button>
              <Button variant="contained" onClick={handleSalvar}>
                Salvar
              </Button>
            </Box>
          </Box>
        </DialogContent>
      </Dialog>
    </>
  )
}

export default Tabelas

