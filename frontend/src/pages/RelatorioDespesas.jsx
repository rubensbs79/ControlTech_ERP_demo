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
  Alert,
  Card,
  CardContent,
  ButtonGroup,
  OutlinedInput,
  Checkbox,
  ListItemText,
} from '@mui/material'
import { relatorioDespesasService } from '../services/relatorioDespesasService'
import { tipoDespesaService } from '../services/tipoDespesaService'
import { usuarioService } from '../services/usuarioService'
import { campanhaEventoService } from '../services/campanhaEventoService'
import { useAuth } from '../context/AuthContext'
import { useSindicato } from '../context/SindicatoContext'
import { Loading } from '../components/common/Loading'
import { formatCurrency, formatDate } from '../utils/formatters'
import { toast } from 'react-toastify'
import dayjs from 'dayjs'
import { Download as DownloadIcon } from '@mui/icons-material'

const RelatorioDespesas = () => {
  const { isMaster } = useAuth()
  const { empresaIdSelecionada } = useSindicato()
  const [agrupamento, setAgrupamento] = useState('cronologico')
  const [dataInicio, setDataInicio] = useState(dayjs().startOf('month').format('YYYY-MM-DD'))
  const [dataFim, setDataFim] = useState(dayjs().format('YYYY-MM-DD'))
  const [tipoId, setTipoId] = useState('')
  const [campanhaEventoId, setCampanhaEventoId] = useState('')
  const [usuarioIds, setUsuarioIds] = useState([])
  const [loading, setLoading] = useState(false)
  const [dadosAnalitico, setDadosAnalitico] = useState(null)
  const [tiposDespesa, setTiposDespesa] = useState([])
  const [campanhas, setCampanhas] = useState([])
  const [usuarios, setUsuarios] = useState([])

  const carregarTiposDespesa = async () => {
    try {
      const data = await tipoDespesaService.listarTodos()
      setTiposDespesa(data)
    } catch (error) {
      console.error('Erro ao carregar tipos de despesa:', error)
    }
  }

  const carregarUsuarios = async () => {
    try {
      // Filtrar por empresa se for master e tiver empresa selecionada
      const empresaId = (isMaster() && empresaIdSelecionada) ? Number(empresaIdSelecionada) : null
      
      let todosUsuarios = []
      let skip = 0
      const limit = 100
      let continuar = true

      while (continuar) {
        const data = await usuarioService.listar(skip, limit, null, empresaId)
        if (data && Array.isArray(data) && data.length > 0) {
          todosUsuarios = [...todosUsuarios, ...data]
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
    carregarTiposDespesa()
    carregarUsuarios()
    carregarCampanhas()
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
      const data = await relatorioDespesasService.obterAnalitico(
        dataInicio,
        dataFim,
        agrupamento,
        tipoId || null,
        usuarioIds && usuarioIds.length > 0 ? usuarioIds : null,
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
      await relatorioDespesasService.exportarCSV(
        dataInicio,
        dataFim,
        agrupamento,
        tipoId || null,
        usuarioIds && usuarioIds.length > 0 ? usuarioIds : null,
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
      await relatorioDespesasService.exportarPDF(
        dataInicio,
        dataFim,
        agrupamento,
        tipoId || null,
        usuarioIds && usuarioIds.length > 0 ? usuarioIds : null,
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
          Relatório de Despesas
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
                <MenuItem value="tipo">Por Tipo</MenuItem>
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
              <InputLabel>Tipo de Despesa</InputLabel>
              <Select
                value={tipoId}
                label="Tipo de Despesa"
                onChange={(e) => setTipoId(e.target.value)}
              >
                <MenuItem value="">Todos</MenuItem>
                {tiposDespesa.map((tipo) => (
                  <MenuItem key={tipo.id} value={tipo.id}>
                    {tipo.nome}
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
              <InputLabel id="usuarios-select-label">Usuários (Lançadores)</InputLabel>
              <Select
                labelId="usuarios-select-label"
                multiple
                value={usuarioIds}
                onChange={(e) => {
                  const value = e.target.value
                  const selectedIds = typeof value === 'string' ? [] : value
                  setUsuarioIds(selectedIds)
                }}
                input={<OutlinedInput label="Usuários (Lançadores)" />}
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
            <Grid item xs={12} sm={6} md={4}>
              <Card>
                <CardContent>
                  <Typography variant="body2" color="text.secondary">
                    Total
                  </Typography>
                  <Typography variant="h6" color="error">
                    {formatCurrency(dadosAnalitico.total)}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={4}>
              <Card>
                <CardContent>
                  <Typography variant="body2" color="text.secondary">
                    Quantidade
                  </Typography>
                  <Typography variant="h6" color="error">
                    {dadosAnalitico.quantidade || 0}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={4}>
              <Card>
                <CardContent>
                  <Typography variant="body2" color="text.secondary">
                    Valor Médio
                  </Typography>
                  <Typography variant="h6" color="error">
                    {formatCurrency(dadosAnalitico.valor_medio || 0)}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* Tabela de Dados */}
          <Paper>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Data</TableCell>
                    <TableCell>Tipo</TableCell>
                    <TableCell>Campanha/Evento</TableCell>
                    <TableCell align="right">Valor</TableCell>
                    <TableCell>Lançado Por</TableCell>
                    <TableCell>Descrição</TableCell>
                    <TableCell>Documento</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {dadosAnalitico.despesas && dadosAnalitico.despesas.length > 0 ? (
                    dadosAnalitico.despesas.map((despesa, index) => (
                      <TableRow key={index}>
                        <TableCell>{formatDate(despesa.data)}</TableCell>
                        <TableCell>{despesa.tipo}</TableCell>
                        <TableCell>{despesa.campanha || 'N/A'}</TableCell>
                        <TableCell align="right" sx={{ fontWeight: 'bold', color: 'error.main' }}>
                          {formatCurrency(despesa.valor)}
                        </TableCell>
                        <TableCell>{despesa.lancado_por || 'N/A'}</TableCell>
                        <TableCell>{despesa.descricao || '-'}</TableCell>
                        <TableCell>{despesa.documento}</TableCell>
                      </TableRow>
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={7} align="center">
                        Nenhuma despesa encontrada para o período.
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
          Utilize os filtros acima para buscar os dados do relatório de despesas.
        </Alert>
      )}
    </Container>
  )
}

export default RelatorioDespesas






