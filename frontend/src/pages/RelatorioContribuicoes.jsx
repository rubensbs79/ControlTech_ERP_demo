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
  TextField,
  Box,
  Typography,
  Grid,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  Alert,
  Card,
  CardContent,
  ButtonGroup,
  OutlinedInput,
  Checkbox,
  ListItemText,
} from '@mui/material'
import { relatorioContribuicoesService } from '../services/relatorioContribuicoesService'
import { categoriaService } from '../services/categoriaService'
import { usuarioService } from '../services/usuarioService'
import classeService from '../services/classeService'
import { campanhaEventoService } from '../services/campanhaEventoService'
import { useAuth } from '../context/AuthContext'
import { useSindicato } from '../context/SindicatoContext'
import { Loading } from '../components/common/Loading'
import { formatCurrency, formatDate } from '../utils/formatters'
import { toast } from 'react-toastify'
import dayjs from 'dayjs'
import { Download as DownloadIcon, ArrowUpward, ArrowDownward } from '@mui/icons-material'

const RelatorioContribuicoes = () => {
  const { isMaster } = useAuth()
  const { empresaIdSelecionada } = useSindicato()
  const [agrupamento, setAgrupamento] = useState('cronologico')
  const [dataInicio, setDataInicio] = useState(dayjs().startOf('month').format('YYYY-MM-DD'))
  const [dataFim, setDataFim] = useState(dayjs().format('YYYY-MM-DD'))
  const [statusFilter, setStatusFilter] = useState('')
  const [categoriaId, setCategoriaId] = useState('')
  const [campanhaEventoId, setCampanhaEventoId] = useState('')
  const [usuarioIds, setUsuarioIds] = useState([]) // Array de IDs selecionados
  const [classeIds, setClasseIds] = useState([]) // Array de IDs de classes selecionadas
  const [loading, setLoading] = useState(false)
  const [dadosAnalitico, setDadosAnalitico] = useState(null)
  const [categorias, setCategorias] = useState([])
  const [campanhas, setCampanhas] = useState([])
  const [usuarios, setUsuarios] = useState([])
  const [classes, setClasses] = useState([])
  // Estados para ordenação
  const [orderBy, setOrderBy] = useState('data') // Coluna padrão
  const [order, setOrder] = useState('desc') // Ordem padrão: mais recente primeiro

  // Função para ordenar os dados
  const handleRequestSort = (property) => {
    const isAsc = orderBy === property && order === 'asc'
    setOrder(isAsc ? 'desc' : 'asc')
    setOrderBy(property)
  }

  // Função para ordenar array de contribuições
  const sortContribuicoes = (contribuicoes) => {
    if (!contribuicoes || contribuicoes.length === 0) return []
    
    return [...contribuicoes].sort((a, b) => {
      let aValue, bValue
      
      switch (orderBy) {
        case 'data':
          aValue = new Date(a.data)
          bValue = new Date(b.data)
          break
        case 'usuario':
          aValue = (a.usuario || '').toLowerCase()
          bValue = (b.usuario || '').toLowerCase()
          break
        case 'categoria':
          aValue = (a.categoria || '').toLowerCase()
          bValue = (b.categoria || '').toLowerCase()
          break
        case 'campanha':
          aValue = (a.campanha || '').toLowerCase()
          bValue = (b.campanha || '').toLowerCase()
          break
        case 'valor':
          aValue = parseFloat(a.valor) || 0
          bValue = parseFloat(b.valor) || 0
          break
        case 'status':
          aValue = (a.status || '').toLowerCase()
          bValue = (b.status || '').toLowerCase()
          break
        case 'documento':
          aValue = (a.documento || '').toLowerCase()
          bValue = (b.documento || '').toLowerCase()
          break
        default:
          return 0
      }
      
      if (aValue < bValue) {
        return order === 'asc' ? -1 : 1
      }
      if (aValue > bValue) {
        return order === 'asc' ? 1 : -1
      }
      return 0
    })
  }

  const carregarCategorias = async () => {
    try {
      const data = await categoriaService.listarTodos()
      setCategorias(data)
    } catch (error) {
      console.error('Erro ao carregar categorias:', error)
    }
  }

  const carregarUsuarios = async () => {
    try {
      // Filtrar por empresa se for master e tiver empresa selecionada
      const empresaId = (isMaster() && empresaIdSelecionada) ? Number(empresaIdSelecionada) : null
      
      // O endpoint tem limite máximo de 100, então fazemos múltiplas requisições se necessário
      let todosUsuarios = []
      let skip = 0
      const limit = 100
      let continuar = true

      while (continuar) {
        const data = await usuarioService.listar(skip, limit, null, empresaId)
        if (data && Array.isArray(data) && data.length > 0) {
          todosUsuarios = [...todosUsuarios, ...data]
          // Se retornou menos que o limite, não há mais páginas
          if (data.length < limit) {
            continuar = false
          } else {
            skip += limit
          }
        } else {
          continuar = false
        }
      }

      setUsuarios(todosUsuarios)
    } catch (error) {
      console.error('Erro ao carregar usuários:', error)
      // Em caso de erro, tentar carregar apenas o primeiro lote
      try {
        const empresaId = (isMaster() && empresaIdSelecionada) ? Number(empresaIdSelecionada) : null
        const data = await usuarioService.listar(0, 100, null, empresaId)
        setUsuarios(Array.isArray(data) ? data : [])
      } catch (e) {
        console.error('Erro ao carregar primeiro lote de usuários:', e)
        setUsuarios([])
      }
    }
  }

  const carregarClasses = async () => {
    try {
      const data = await classeService.listar()
      setClasses(data)
    } catch (error) {
      console.error('Erro ao carregar classes:', error)
    }
  }

  const carregarCampanhas = async () => {
    try {
      const empresaId = (isMaster() && empresaIdSelecionada) ? Number(empresaIdSelecionada) : null
      const data = await campanhaEventoService.listarAtivas(empresaId)
      setCampanhas(data || [])
    } catch (error) {
      console.error('Erro ao carregar campanhas:', error)
    }
  }

  useEffect(() => {
    carregarCategorias()
    carregarCampanhas()
    carregarUsuarios()
    carregarClasses()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [empresaIdSelecionada])

  const carregarDados = async () => {
    if (!dataInicio || !dataFim) {
      toast.error('Selecione as datas de início e fim')
      return
    }

    if (dayjs(dataInicio).isAfter(dayjs(dataFim))) {
      toast.error('Data de início deve ser anterior à data de fim')
      return
    }

    setLoading(true)
    try {
      const data = await relatorioContribuicoesService.obterAnalitico(
        dataInicio,
        dataFim,
        agrupamento,
        statusFilter || null,
        categoriaId || null,
        usuarioIds && usuarioIds.length > 0 ? usuarioIds : null,
        classeIds && classeIds.length > 0 ? classeIds : null,
        campanhaEventoId || null
      )
      setDadosAnalitico(data)
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao carregar relatório')
      console.error('Erro:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleExportarCSV = async () => {
    if (!dataInicio || !dataFim) {
      toast.error('Selecione as datas de início e fim')
      return
    }

    try {
      setLoading(true)
      await relatorioContribuicoesService.exportarCSV(
        dataInicio,
        dataFim,
        agrupamento,
        statusFilter || null,
        categoriaId || null,
        usuarioIds && usuarioIds.length > 0 ? usuarioIds : null,
        classeIds && classeIds.length > 0 ? classeIds : null,
        campanhaEventoId || null
      )
      toast.success('Relatório CSV exportado com sucesso!')
    } catch (error) {
      toast.error('Erro ao exportar CSV')
      console.error('Erro ao exportar CSV:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleExportarPDF = async () => {
    if (!dataInicio || !dataFim) {
      toast.error('Selecione as datas de início e fim')
      return
    }

    try {
      setLoading(true)
      await relatorioContribuicoesService.exportarPDF(
        dataInicio,
        dataFim,
        agrupamento,
        statusFilter || null,
        categoriaId || null,
        usuarioIds && usuarioIds.length > 0 ? usuarioIds : null,
        classeIds && classeIds.length > 0 ? classeIds : null,
        campanhaEventoId || null
      )
      toast.success('Relatório PDF exportado com sucesso!')
    } catch (error) {
      toast.error('Erro ao exportar PDF')
      console.error('Erro ao exportar PDF:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading && !dadosAnalitico) {
    return <Loading />
  }

  return (
    <Container maxWidth="xl">
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" gutterBottom>
          Relatório de Contribuições
        </Typography>
        <ButtonGroup variant="contained" disabled={loading || !dadosAnalitico}>
          <Button onClick={handleExportarCSV} startIcon={<DownloadIcon />}>
            Exportar CSV
          </Button>
          <Button onClick={handleExportarPDF} startIcon={<DownloadIcon />}>
            Exportar PDF
          </Button>
        </ButtonGroup>
      </Box>

      {/* Filtros */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} sm={6} md={2}>
            <FormControl fullWidth>
              <InputLabel>Agrupamento</InputLabel>
              <Select
                value={agrupamento}
                label="Agrupamento"
                onChange={(e) => setAgrupamento(e.target.value)}
              >
                <MenuItem value="cronologico">Cronológico</MenuItem>
                <MenuItem value="categoria">Por Categoria</MenuItem>
                <MenuItem value="usuario">Por Usuário</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <TextField
              fullWidth
              label="Data Início"
              type="date"
              value={dataInicio}
              onChange={(e) => setDataInicio(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <TextField
              fullWidth
              label="Data Fim"
              type="date"
              value={dataFim}
              onChange={(e) => setDataFim(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <FormControl fullWidth>
              <InputLabel>Status</InputLabel>
              <Select
                value={statusFilter}
                label="Status"
                onChange={(e) => setStatusFilter(e.target.value)}
              >
                <MenuItem value="">Todos</MenuItem>
                <MenuItem value="PENDENTE">Pendente</MenuItem>
                <MenuItem value="APROVADO">Aprovado</MenuItem>
                <MenuItem value="REPROVADO">Reprovado</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <FormControl fullWidth>
              <InputLabel>Categoria</InputLabel>
              <Select
                value={categoriaId}
                label="Categoria"
                onChange={(e) => setCategoriaId(e.target.value)}
              >
                <MenuItem value="">Todas</MenuItem>
                {categorias.map((cat) => (
                  <MenuItem key={cat.id} value={cat.id}>
                    {cat.nome}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <FormControl fullWidth>
              <InputLabel>Campanha/Evento</InputLabel>
              <Select
                value={campanhaEventoId}
                label="Campanha/Evento"
                onChange={(e) => setCampanhaEventoId(e.target.value)}
              >
                <MenuItem value="">Todas</MenuItem>
                {campanhas.map((campanha) => (
                  <MenuItem key={campanha.id} value={campanha.id}>
                    {campanha.nome} {campanha.is_padrao ? '(Padrão)' : ''}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <FormControl fullWidth>
              <InputLabel id="usuarios-select-label">Usuários</InputLabel>
              <Select
                labelId="usuarios-select-label"
                multiple
                value={usuarioIds}
                onChange={(e) => {
                  const value = e.target.value
                  // Material-UI Select multiple sempre retorna um array
                  const selectedIds = typeof value === 'string' ? [] : value
                  setUsuarioIds(selectedIds)
                }}
                input={<OutlinedInput label="Usuários" />}
                renderValue={(selected) => {
                  if (!selected || selected.length === 0) {
                    return 'Todos'
                  }
                  if (selected.length === 1) {
                    const user = usuarios.find(u => u.id === selected[0])
                    return user ? user.nome : ''
                  }
                  return `${selected.length} usuários selecionados`
                }}
                MenuProps={{
                  PaperProps: {
                    style: {
                      maxHeight: 300,
                      width: 300,
                    },
                  },
                }}
              >
                {usuarios.map((user) => {
                  const isSelected = usuarioIds.some(id => id === user.id)
                  return (
                    <MenuItem key={user.id} value={user.id}>
                      <Checkbox checked={isSelected} />
                      <ListItemText primary={user.nome} />
                    </MenuItem>
                  )
                })}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <FormControl fullWidth>
              <InputLabel id="classes-select-label">Classes de Usuário</InputLabel>
              <Select
                labelId="classes-select-label"
                multiple
                value={classeIds}
                onChange={(e) => {
                  const value = e.target.value
                  const selectedIds = typeof value === 'string' ? [] : value
                  setClasseIds(selectedIds)
                }}
                input={<OutlinedInput label="Classes de Usuário" />}
                renderValue={(selected) => {
                  if (!selected || selected.length === 0) {
                    return 'Todas'
                  }
                  if (selected.length === 1) {
                    const classe = classes.find(c => c.id === selected[0])
                    return classe ? classe.nome : ''
                  }
                  return `${selected.length} classes selecionadas`
                }}
                MenuProps={{
                  PaperProps: {
                    style: {
                      maxHeight: 300,
                      width: 300,
                    },
                  },
                }}
              >
                {classes.map((classe) => {
                  const isSelected = classeIds.some(id => id === classe.id)
                  return (
                    <MenuItem key={classe.id} value={classe.id}>
                      <Checkbox checked={isSelected} />
                      <ListItemText primary={classe.nome} />
                    </MenuItem>
                  )
                })}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <Button
              fullWidth
              variant="contained"
              onClick={carregarDados}
              disabled={loading}
              sx={{ height: '56px' }}
            >
              {loading ? 'Carregando...' : 'Buscar'}
            </Button>
          </Grid>
        </Grid>
      </Paper>

      {dadosAnalitico && (
        <>
          {/* Resumo */}
          <Grid container spacing={2} sx={{ mb: 3 }}>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Typography variant="body2" color="text.secondary">
                    Total
                  </Typography>
                  <Typography variant="h6" color="primary">
                    {formatCurrency(dadosAnalitico.total)}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Typography variant="body2" color="text.secondary">
                    Quantidade
                  </Typography>
                  <Typography variant="h6" color="primary">
                    {dadosAnalitico.quantidade || 0}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Typography variant="body2" color="text.secondary">
                    Valor Médio
                  </Typography>
                  <Typography variant="h6" color="primary">
                    {formatCurrency(dadosAnalitico.valor_medio || 0)}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            {dadosAnalitico.total_por_status && (
              <Grid item xs={12} sm={6} md={3}>
                <Card>
                  <CardContent>
                    <Typography variant="body2" color="text.secondary">
                      Total por Status
                    </Typography>
                    {Object.entries(dadosAnalitico.total_por_status).map(([status, valor]) => (
                      <Typography key={status} variant="body2">
                        {status}: {formatCurrency(valor)}
                      </Typography>
                    ))}
                  </CardContent>
                </Card>
              </Grid>
            )}
          </Grid>

          {/* Tabela de Dados */}
          <Paper>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell 
                      onClick={() => handleRequestSort('data')}
                      sx={{ cursor: 'pointer', userSelect: 'none', '&:hover': { backgroundColor: '#f5f5f5' } }}
                    >
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                        Data
                        {orderBy === 'data' && (
                          order === 'asc' ? <ArrowUpward fontSize="small" /> : <ArrowDownward fontSize="small" />
                        )}
                      </Box>
                    </TableCell>
                    <TableCell 
                      onClick={() => handleRequestSort('usuario')}
                      sx={{ cursor: 'pointer', userSelect: 'none', '&:hover': { backgroundColor: '#f5f5f5' } }}
                    >
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                        Usuário
                        {orderBy === 'usuario' && (
                          order === 'asc' ? <ArrowUpward fontSize="small" /> : <ArrowDownward fontSize="small" />
                        )}
                      </Box>
                    </TableCell>
                    <TableCell 
                      onClick={() => handleRequestSort('categoria')}
                      sx={{ cursor: 'pointer', userSelect: 'none', '&:hover': { backgroundColor: '#f5f5f5' } }}
                    >
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                        Categoria
                        {orderBy === 'categoria' && (
                          order === 'asc' ? <ArrowUpward fontSize="small" /> : <ArrowDownward fontSize="small" />
                        )}
                      </Box>
                    </TableCell>
                    <TableCell 
                      onClick={() => handleRequestSort('campanha')}
                      sx={{ cursor: 'pointer', userSelect: 'none', '&:hover': { backgroundColor: '#f5f5f5' } }}
                    >
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                        Campanha/Evento
                        {orderBy === 'campanha' && (
                          order === 'asc' ? <ArrowUpward fontSize="small" /> : <ArrowDownward fontSize="small" />
                        )}
                      </Box>
                    </TableCell>
                    <TableCell 
                      align="right"
                      onClick={() => handleRequestSort('valor')}
                      sx={{ cursor: 'pointer', userSelect: 'none', '&:hover': { backgroundColor: '#f5f5f5' } }}
                    >
                      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: 0.5 }}>
                        Valor
                        {orderBy === 'valor' && (
                          order === 'asc' ? <ArrowUpward fontSize="small" /> : <ArrowDownward fontSize="small" />
                        )}
                      </Box>
                    </TableCell>
                    <TableCell 
                      onClick={() => handleRequestSort('status')}
                      sx={{ cursor: 'pointer', userSelect: 'none', '&:hover': { backgroundColor: '#f5f5f5' } }}
                    >
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                        Status
                        {orderBy === 'status' && (
                          order === 'asc' ? <ArrowUpward fontSize="small" /> : <ArrowDownward fontSize="small" />
                        )}
                      </Box>
                    </TableCell>
                    <TableCell 
                      onClick={() => handleRequestSort('documento')}
                      sx={{ cursor: 'pointer', userSelect: 'none', '&:hover': { backgroundColor: '#f5f5f5' } }}
                    >
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                        Documento
                        {orderBy === 'documento' && (
                          order === 'asc' ? <ArrowUpward fontSize="small" /> : <ArrowDownward fontSize="small" />
                        )}
                      </Box>
                    </TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {dadosAnalitico.contribuicoes && dadosAnalitico.contribuicoes.length > 0 ? (
                    sortContribuicoes(dadosAnalitico.contribuicoes).map((contrib, index) => (
                      <TableRow key={index}>
                        <TableCell>{formatDate(contrib.data)}</TableCell>
                        <TableCell>{contrib.usuario}</TableCell>
                        <TableCell>{contrib.categoria}</TableCell>
                        <TableCell>{contrib.campanha || 'N/A'}</TableCell>
                        <TableCell align="right" sx={{ fontWeight: 'bold' }}>
                          {formatCurrency(contrib.valor)}
                        </TableCell>
                        <TableCell>
                          <Chip
                            label={contrib.status}
                            size="small"
                            color={
                              contrib.status === 'Aprovado'
                                ? 'success'
                                : contrib.status === 'Pendente'
                                ? 'warning'
                                : 'error'
                            }
                          />
                        </TableCell>
                        <TableCell>{contrib.documento}</TableCell>
                      </TableRow>
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={7} align="center">
                        Nenhuma contribuição encontrada para o período.
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>
        </>
      )}

      {!loading && !dadosAnalitico && (
        <Alert severity="info">
          Utilize os filtros acima para buscar os dados do relatório de contribuições.
        </Alert>
      )}
    </Container>
  )
}

export default RelatorioContribuicoes
