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
  TextField,
  Box,
  Typography,
  Chip,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Grid,
  Card,
  CardContent,
} from '@mui/material'
import { Visibility, FilterList, Restore } from '@mui/icons-material'
import { logExclusaoService } from '../services/logExclusaoService'
import { Loading } from '../components/common/Loading'
import { formatCurrency, formatDate, formatDateTime } from '../utils/formatters'
import { toast } from 'react-toastify'

const LogsExclusao = () => {
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(true)
  const [filtroTipo, setFiltroTipo] = useState('')
  const [filtroDataInicio, setFiltroDataInicio] = useState('')
  const [filtroDataFim, setFiltroDataFim] = useState('')
  const [openDetalhes, setOpenDetalhes] = useState(false)
  const [logSelecionado, setLogSelecionado] = useState(null)

  const carregarLogs = async () => {
    setLoading(true)
    try {
      const filters = {}
      if (filtroTipo) filters.tipo_registro = filtroTipo
      if (filtroDataInicio) filters.data_inicio = filtroDataInicio
      if (filtroDataFim) filters.data_fim = filtroDataFim
      
      const data = await logExclusaoService.listar(filters)
      setLogs(data)
    } catch (error) {
      toast.error('Erro ao carregar logs de exclusão')
      console.error('Erro:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    carregarLogs()
  }, [])

  const handleVerDetalhes = (log) => {
    setLogSelecionado(log)
    setOpenDetalhes(true)
  }

  const handleFiltrar = () => {
    carregarLogs()
  }

  const handleRestaurar = async (log) => {
    const tipoLabel = getTipoLabel(log.tipo_registro)
    const confirmMessage = `Deseja realmente restaurar este registro de ${tipoLabel} no valor de ${formatCurrency(log.valor || 0)}?`
    
    if (window.confirm(confirmMessage)) {
      try {
        await logExclusaoService.restaurar(log.id)
        toast.success(`${tipoLabel} restaurada com sucesso!`)
        carregarLogs()
        setOpenDetalhes(false)
      } catch (error) {
        toast.error(error.response?.data?.detail || 'Erro ao restaurar registro')
      }
    }
  }

  const getTipoLabel = (tipo) => {
    return tipo === 'contribuicao' ? 'Contribuição' : 'Despesa'
  }

  const getTipoColor = (tipo) => {
    return tipo === 'contribuicao' ? 'primary' : 'secondary'
  }

  if (loading) {
    return <Loading />
  }

  return (
    <Container maxWidth="xl">
      <Typography variant="h4" gutterBottom>
        Logs de Exclusão
      </Typography>

      {/* Filtros */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} sm={3}>
            <TextField
              fullWidth
              select
              label="Tipo de Registro"
              value={filtroTipo}
              onChange={(e) => setFiltroTipo(e.target.value)}
              SelectProps={{ native: true }}
            >
              <option value="">Todos</option>
              <option value="contribuicao">Contribuição</option>
              <option value="despesa">Despesa</option>
            </TextField>
          </Grid>
          <Grid item xs={12} sm={3}>
            <TextField
              fullWidth
              label="Data Início"
              type="date"
              value={filtroDataInicio}
              onChange={(e) => setFiltroDataInicio(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
          </Grid>
          <Grid item xs={12} sm={3}>
            <TextField
              fullWidth
              label="Data Fim"
              type="date"
              value={filtroDataFim}
              onChange={(e) => setFiltroDataFim(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
          </Grid>
          <Grid item xs={12} sm={3}>
            <Button
              fullWidth
              variant="contained"
              startIcon={<FilterList />}
              onClick={handleFiltrar}
              sx={{ height: '56px' }}
            >
              Filtrar
            </Button>
          </Grid>
        </Grid>
      </Paper>

      {/* Tabela de Logs */}
      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Data/Hora Exclusão</TableCell>
              <TableCell>Tipo</TableCell>
              <TableCell>ID Registro</TableCell>
              <TableCell>Valor</TableCell>
              <TableCell>Data Original</TableCell>
              <TableCell>Excluído Por</TableCell>
              <TableCell>Status</TableCell>
              <TableCell align="right">Ações</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {logs.length === 0 ? (
              <TableRow>
                <TableCell colSpan={8} align="center">
                  <Typography variant="body2" color="text.secondary">
                    Nenhum log encontrado
                  </Typography>
                </TableCell>
              </TableRow>
            ) : (
              logs.map((log) => (
                <TableRow key={log.id}>
                  <TableCell>{formatDateTime(log.created_at)}</TableCell>
                  <TableCell>
                    <Chip
                      label={getTipoLabel(log.tipo_registro)}
                      color={getTipoColor(log.tipo_registro)}
                      size="small"
                    />
                  </TableCell>
                  <TableCell>#{log.registro_id}</TableCell>
                  <TableCell>{formatCurrency(log.valor || 0)}</TableCell>
                  <TableCell>
                    {log.data_registro ? formatDate(log.data_registro) : '-'}
                  </TableCell>
                  <TableCell>{log.excluidor?.nome || 'N/A'}</TableCell>
                  <TableCell>
                    {log.restaurado ? (
                      <Chip
                        label="Restaurado"
                        color="success"
                        size="small"
                      />
                    ) : (
                      <Chip
                        label="Excluído"
                        color="default"
                        size="small"
                      />
                    )}
                  </TableCell>
                  <TableCell align="right">
                    <Button
                      size="small"
                      startIcon={<Visibility />}
                      onClick={() => handleVerDetalhes(log)}
                      sx={{ mr: 1 }}
                    >
                      Detalhes
                    </Button>
                    {!log.restaurado && (
                      <Button
                        size="small"
                        variant="contained"
                        color="success"
                        startIcon={<Restore />}
                        onClick={() => handleRestaurar(log)}
                      >
                        Restaurar
                      </Button>
                    )}
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </TableContainer>

      {/* Dialog de Detalhes */}
      <Dialog
        open={openDetalhes}
        onClose={() => setOpenDetalhes(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          Detalhes do Log de Exclusão
        </DialogTitle>
        <DialogContent>
          {logSelecionado && (
            <Box sx={{ pt: 2 }}>
              <Grid container spacing={2}>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body2" color="text.secondary">
                    Tipo de Registro
                  </Typography>
                  <Chip
                    label={getTipoLabel(logSelecionado.tipo_registro)}
                    color={getTipoColor(logSelecionado.tipo_registro)}
                    size="small"
                  />
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body2" color="text.secondary">
                    ID do Registro Excluído
                  </Typography>
                  <Typography variant="body1">#{logSelecionado.registro_id}</Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body2" color="text.secondary">
                    Valor
                  </Typography>
                  <Typography variant="body1">
                    {formatCurrency(logSelecionado.valor || 0)}
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body2" color="text.secondary">
                    Data do Registro Original
                  </Typography>
                  <Typography variant="body1">
                    {logSelecionado.data_registro ? formatDate(logSelecionado.data_registro) : '-'}
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body2" color="text.secondary">
                    Excluído Por
                  </Typography>
                  <Typography variant="body1">
                    {logSelecionado.excluidor?.nome || 'N/A'}
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="body2" color="text.secondary">
                    Data/Hora da Exclusão
                  </Typography>
                  <Typography variant="body1">
                    {formatDateTime(logSelecionado.created_at)}
                  </Typography>
                </Grid>
                {logSelecionado.restaurado && (
                  <>
                    <Grid item xs={12} sm={6}>
                      <Typography variant="body2" color="text.secondary">
                        Status
                      </Typography>
                      <Chip
                        label="Restaurado"
                        color="success"
                        size="small"
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <Typography variant="body2" color="text.secondary">
                        Restaurado Por
                      </Typography>
                      <Typography variant="body1">
                        {logSelecionado.restaurador?.nome || 'N/A'}
                      </Typography>
                    </Grid>
                    {logSelecionado.data_restauracao && (
                      <Grid item xs={12} sm={6}>
                        <Typography variant="body2" color="text.secondary">
                          Data/Hora da Restauração
                        </Typography>
                        <Typography variant="body1">
                          {formatDateTime(logSelecionado.data_restauracao)}
                        </Typography>
                      </Grid>
                    )}
                  </>
                )}
                {logSelecionado.motivo && (
                  <Grid item xs={12}>
                    <Typography variant="body2" color="text.secondary">
                      Motivo da Exclusão
                    </Typography>
                    <Typography variant="body1">{logSelecionado.motivo}</Typography>
                  </Grid>
                )}
                <Grid item xs={12}>
                  <Typography variant="body2" color="text.secondary" gutterBottom>
                    Dados Completos do Registro Excluído
                  </Typography>
                  <Card variant="outlined">
                    <CardContent>
                      <pre style={{ 
                        whiteSpace: 'pre-wrap', 
                        wordWrap: 'break-word',
                        fontSize: '0.875rem',
                        margin: 0,
                        maxHeight: '400px',
                        overflow: 'auto'
                      }}>
                        {logSelecionado.dados_registro 
                          ? JSON.stringify(JSON.parse(logSelecionado.dados_registro), null, 2)
                          : 'Nenhum dado disponível'}
                      </pre>
                    </CardContent>
                  </Card>
                </Grid>
              </Grid>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          {logSelecionado && !logSelecionado.restaurado && (
            <Button
              variant="contained"
              color="success"
              startIcon={<Restore />}
              onClick={() => {
                handleRestaurar(logSelecionado)
              }}
            >
              Restaurar Registro
            </Button>
          )}
          <Button onClick={() => setOpenDetalhes(false)}>Fechar</Button>
        </DialogActions>
      </Dialog>
    </Container>
  )
}

export default LogsExclusao

