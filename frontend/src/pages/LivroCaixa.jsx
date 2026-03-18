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
  Tabs,
  Tab,
  Chip,
  Alert,
  Card,
  CardContent,
} from '@mui/material'
import { livroCaixaService } from '../services/livroCaixaService'
import { campanhaEventoService } from '../services/campanhaEventoService'
import { useAuth } from '../context/AuthContext'
import { useSindicato } from '../context/SindicatoContext'
import { Loading } from '../components/common/Loading'
import { formatCurrency, formatDate } from '../utils/formatters'
import { toast } from 'react-toastify'
import dayjs from 'dayjs'
import { Download as DownloadIcon } from '@mui/icons-material'

const LivroCaixa = () => {
  const { isMaster } = useAuth()
  const { empresaIdSelecionada } = useSindicato()
  const [tipoVisualizacao, setTipoVisualizacao] = useState('analitico')
  const [dataInicio, setDataInicio] = useState(dayjs().startOf('month').format('YYYY-MM-DD'))
  const [dataFim, setDataFim] = useState(dayjs().format('YYYY-MM-DD'))
  const [campanhaEventoId, setCampanhaEventoId] = useState('')
  const [incluirFechamentos, setIncluirFechamentos] = useState(true)
  const [loading, setLoading] = useState(false)
  const [dadosAnalitico, setDadosAnalitico] = useState(null)
  const [dadosSintetico, setDadosSintetico] = useState(null)
  const [abaFechamento, setAbaFechamento] = useState(0)
  const [campanhas, setCampanhas] = useState([])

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
      if (tipoVisualizacao === 'analitico') {
        const data = await livroCaixaService.obterAnalitico(dataInicio, dataFim, incluirFechamentos, campanhaEventoId || null)
        setDadosAnalitico(data)
      } else {
        const data = await livroCaixaService.obterSintetico(dataInicio, dataFim, incluirFechamentos, campanhaEventoId || null)
        setDadosSintetico(data)
      }
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao carregar livro caixa')
      console.error('Erro:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (dataInicio && dataFim) {
      carregarDados()
    }
  }, [tipoVisualizacao])

  const handleExportarCSV = async () => {
    if (!dataInicio || !dataFim) {
      toast.error('Selecione as datas de início e fim')
      return
    }

    try {
      setLoading(true)
      await livroCaixaService.exportarCSV(dataInicio, dataFim, tipoVisualizacao, campanhaEventoId || null)
      toast.success('Arquivo CSV exportado com sucesso')
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao exportar CSV')
      console.error('Erro:', error)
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
      await livroCaixaService.exportarPDF(dataInicio, dataFim, tipoVisualizacao, campanhaEventoId || null)
      toast.success('Arquivo PDF exportado com sucesso')
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao exportar PDF')
      console.error('Erro:', error)
    } finally {
      setLoading(false)
    }
  }

  const dadosAtuais = tipoVisualizacao === 'analitico' ? dadosAnalitico : dadosSintetico

  if (loading && !dadosAtuais) {
    return <Loading />
  }

  return (
    <Container maxWidth="xl">
      <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
        Livro Caixa
      </Typography>

      {/* Filtros */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} sm={6} md={2}>
            <FormControl fullWidth>
              <InputLabel>Visualização</InputLabel>
              <Select
                value={tipoVisualizacao}
                label="Visualização"
                onChange={(e) => setTipoVisualizacao(e.target.value)}
              >
                <MenuItem value="analitico">Analítico</MenuItem>
                <MenuItem value="sintetico">Sintético</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <TextField
              fullWidth
              label="Data Início"
              type="date"
              value={dataInicio}
              onChange={(e) => setDataInicio(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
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
          {dadosAtuais && (
            <>
              <Grid item xs={12} sm={6} md={2}>
                <Button
                  fullWidth
                  variant="outlined"
                  startIcon={<DownloadIcon />}
                  onClick={handleExportarCSV}
                  disabled={loading || !dadosAtuais}
                  sx={{ height: '56px' }}
                >
                  Exportar CSV
                </Button>
              </Grid>
              <Grid item xs={12} sm={6} md={2}>
                <Button
                  fullWidth
                  variant="outlined"
                  startIcon={<DownloadIcon />}
                  onClick={handleExportarPDF}
                  disabled={loading || !dadosAtuais}
                  sx={{ height: '56px' }}
                >
                  Exportar PDF
                </Button>
              </Grid>
            </>
          )}
        </Grid>
      </Paper>

      {dadosAtuais && (
        <>
          {/* Resumo */}
          <Grid container spacing={2} sx={{ mb: 3 }}>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Typography variant="body2" color="text.secondary">
                    Saldo Inicial
                  </Typography>
                  <Typography variant="h6" color={dadosAtuais.saldo_inicial >= 0 ? 'success.main' : 'error.main'}>
                    {formatCurrency(dadosAtuais.saldo_inicial)}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Typography variant="body2" color="text.secondary">
                    Total Entradas
                  </Typography>
                  <Typography variant="h6" color="success.main">
                    {formatCurrency(dadosAtuais.total_entradas)}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Typography variant="body2" color="text.secondary">
                    Total Saídas
                  </Typography>
                  <Typography variant="h6" color="error.main">
                    {formatCurrency(dadosAtuais.total_saidas)}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Typography variant="body2" color="text.secondary">
                    Saldo Final
                  </Typography>
                  <Typography variant="h6" color={dadosAtuais.saldo_final >= 0 ? 'success.main' : 'error.main'}>
                    {formatCurrency(dadosAtuais.saldo_final)}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* Totalizadores por Campanha/Evento */}
          {dadosAtuais.totalizadores_por_campanha && dadosAtuais.totalizadores_por_campanha.length > 0 && (
            <Paper sx={{ mb: 3 }}>
              <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
                <Typography variant="h6">Totalizadores por Campanha/Evento</Typography>
              </Box>
              <TableContainer>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>Campanha/Evento</TableCell>
                      <TableCell align="right">Total Entradas</TableCell>
                      <TableCell align="right">Total Saídas</TableCell>
                      <TableCell align="right">Saldo</TableCell>
                      <TableCell align="right">Qtd. Entradas</TableCell>
                      <TableCell align="right">Qtd. Saídas</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {dadosAtuais.totalizadores_por_campanha.map((totalizador, index) => (
                      <TableRow key={index}>
                        <TableCell>
                          <Typography fontWeight={totalizador.campanha_id ? 'medium' : 'normal'}>
                            {totalizador.campanha_nome || 'Sem Campanha'}
                          </Typography>
                        </TableCell>
                        <TableCell align="right">
                          <Typography color="success.main" fontWeight="bold">
                            {formatCurrency(totalizador.total_entradas)}
                          </Typography>
                        </TableCell>
                        <TableCell align="right">
                          <Typography color="error.main" fontWeight="bold">
                            {formatCurrency(totalizador.total_saidas)}
                          </Typography>
                        </TableCell>
                        <TableCell align="right">
                          <Typography
                            fontWeight="bold"
                            color={totalizador.saldo >= 0 ? 'success.main' : 'error.main'}
                          >
                            {formatCurrency(totalizador.saldo)}
                          </Typography>
                        </TableCell>
                        <TableCell align="right">{totalizador.quantidade_entradas}</TableCell>
                        <TableCell align="right">{totalizador.quantidade_saidas}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </Paper>
          )}

          {/* Tabela de Movimentações */}
          <Paper sx={{ mb: 3 }}>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Data</TableCell>
                    <TableCell>Tipo</TableCell>
                    <TableCell>Descrição</TableCell>
                    <TableCell>Documento</TableCell>
                    {tipoVisualizacao === 'analitico' && <TableCell>Categoria</TableCell>}
                    <TableCell align="right">Entrada</TableCell>
                    <TableCell align="right">Saída</TableCell>
                    <TableCell align="right">Saldo Diário</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {dadosAtuais.movimentacoes && dadosAtuais.movimentacoes.length > 0 ? (
                    dadosAtuais.movimentacoes.map((mov, index) => (
                      <TableRow key={index}>
                        <TableCell>{formatDate(mov.data)}</TableCell>
                        <TableCell>
                          {tipoVisualizacao === 'analitico' ? (
                            <Chip
                              label={mov.tipo === 'receita' ? 'Receita' : 'Despesa'}
                              color={mov.tipo === 'receita' ? 'success' : 'error'}
                              size="small"
                            />
                          ) : (
                            <Chip
                              label="Misto"
                              color="primary"
                              size="small"
                            />
                          )}
                        </TableCell>
                        <TableCell>
                          {tipoVisualizacao === 'sintetico' 
                            ? 'Total do dia' 
                            : (mov.descricao || '-')}
                        </TableCell>
                        <TableCell>{mov.documento || '-'}</TableCell>
                        {tipoVisualizacao === 'analitico' && (
                          <TableCell>{mov.categoria || '-'}</TableCell>
                        )}
                        <TableCell align="right">
                          {(tipoVisualizacao === 'analitico' && mov.entrada) || 
                           (tipoVisualizacao === 'sintetico' && mov.total_entradas) ? (
                            <Typography color="success.main" fontWeight="bold">
                              {formatCurrency(tipoVisualizacao === 'analitico' ? mov.entrada : mov.total_entradas)}
                            </Typography>
                          ) : (
                            '-'
                          )}
                        </TableCell>
                        <TableCell align="right">
                          {(tipoVisualizacao === 'analitico' && mov.saida) || 
                           (tipoVisualizacao === 'sintetico' && mov.total_saidas) ? (
                            <Typography color="error.main" fontWeight="bold">
                              {formatCurrency(tipoVisualizacao === 'analitico' ? mov.saida : mov.total_saidas)}
                            </Typography>
                          ) : (
                            '-'
                          )}
                        </TableCell>
                        <TableCell align="right">
                          <Typography
                            fontWeight="bold"
                            color={mov.saldo_diario >= 0 ? 'success.main' : 'error.main'}
                          >
                            {formatCurrency(mov.saldo_diario)}
                          </Typography>
                        </TableCell>
                      </TableRow>
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={tipoVisualizacao === 'analitico' ? 8 : 7} align="center">
                        <Typography variant="body2" color="text.secondary" sx={{ py: 3 }}>
                          Nenhuma movimentação encontrada no período selecionado
                        </Typography>
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>

          {/* Fechamentos */}
          {incluirFechamentos && dadosAtuais.fechamento_diario && (
            <Paper>
              <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
                <Tabs value={abaFechamento} onChange={(e, newValue) => setAbaFechamento(newValue)}>
                  <Tab label="Fechamento Diário" />
                  <Tab label="Fechamento Mensal" />
                  <Tab label="Fechamento Anual" />
                </Tabs>
              </Box>

              {/* Fechamento Diário */}
              {abaFechamento === 0 && dadosAtuais.fechamento_diario && (
                <TableContainer>
                  <Table>
                    <TableHead>
                      <TableRow>
                        <TableCell>Data</TableCell>
                        <TableCell align="right">Saldo Inicial</TableCell>
                        <TableCell align="right">Total Entradas</TableCell>
                        <TableCell align="right">Total Saídas</TableCell>
                        <TableCell align="right">Saldo Final</TableCell>
                        <TableCell align="right">Qtd. Movimentações</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {dadosAtuais.fechamento_diario.map((fechamento, index) => (
                        <TableRow key={index}>
                          <TableCell>{formatDate(fechamento.data)}</TableCell>
                          <TableCell align="right">{formatCurrency(fechamento.saldo_inicial)}</TableCell>
                          <TableCell align="right">
                            <Typography color="success.main">
                              {formatCurrency(fechamento.total_entradas)}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography color="error.main">
                              {formatCurrency(fechamento.total_saidas)}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography
                              fontWeight="bold"
                              color={fechamento.saldo_final >= 0 ? 'success.main' : 'error.main'}
                            >
                              {formatCurrency(fechamento.saldo_final)}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">{fechamento.quantidade_movimentacoes}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              )}

              {/* Fechamento Mensal */}
              {abaFechamento === 1 && dadosAtuais.fechamento_mensal && (
                <TableContainer>
                  <Table>
                    <TableHead>
                      <TableRow>
                        <TableCell>Mês</TableCell>
                        <TableCell align="right">Saldo Inicial</TableCell>
                        <TableCell align="right">Total Entradas</TableCell>
                        <TableCell align="right">Total Saídas</TableCell>
                        <TableCell align="right">Saldo Final</TableCell>
                        <TableCell align="right">Qtd. Movimentações</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {dadosAtuais.fechamento_mensal.map((fechamento, index) => (
                        <TableRow key={index}>
                          <TableCell>{fechamento.mes}</TableCell>
                          <TableCell align="right">{formatCurrency(fechamento.saldo_inicial)}</TableCell>
                          <TableCell align="right">
                            <Typography color="success.main">
                              {formatCurrency(fechamento.total_entradas)}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography color="error.main">
                              {formatCurrency(fechamento.total_saidas)}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography
                              fontWeight="bold"
                              color={fechamento.saldo_final >= 0 ? 'success.main' : 'error.main'}
                            >
                              {formatCurrency(fechamento.saldo_final)}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">{fechamento.quantidade_movimentacoes}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              )}

              {/* Fechamento Anual */}
              {abaFechamento === 2 && dadosAtuais.fechamento_anual && (
                <TableContainer>
                  <Table>
                    <TableHead>
                      <TableRow>
                        <TableCell>Ano</TableCell>
                        <TableCell align="right">Saldo Inicial</TableCell>
                        <TableCell align="right">Total Entradas</TableCell>
                        <TableCell align="right">Total Saídas</TableCell>
                        <TableCell align="right">Saldo Final</TableCell>
                        <TableCell align="right">Qtd. Movimentações</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {dadosAtuais.fechamento_anual.map((fechamento, index) => (
                        <TableRow key={index}>
                          <TableCell>{fechamento.ano}</TableCell>
                          <TableCell align="right">{formatCurrency(fechamento.saldo_inicial)}</TableCell>
                          <TableCell align="right">
                            <Typography color="success.main">
                              {formatCurrency(fechamento.total_entradas)}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography color="error.main">
                              {formatCurrency(fechamento.total_saidas)}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography
                              fontWeight="bold"
                              color={fechamento.saldo_final >= 0 ? 'success.main' : 'error.main'}
                            >
                              {formatCurrency(fechamento.saldo_final)}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">{fechamento.quantidade_movimentacoes}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              )}
            </Paper>
          )}
        </>
      )}

      {!dadosAtuais && !loading && (
        <Alert severity="info">
          Selecione as datas e clique em "Buscar" para carregar o livro caixa.
        </Alert>
      )}
    </Container>
  )
}

export default LivroCaixa

