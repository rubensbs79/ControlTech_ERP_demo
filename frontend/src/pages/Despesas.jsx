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
  Typography,
  Dialog,
  DialogTitle,
  DialogContent,
} from '@mui/material'
import { Add, Edit, Delete, Visibility } from '@mui/icons-material'
import { despesaService } from '../services/despesaService'
import { tipoDespesaService } from '../services/tipoDespesaService'
import { Loading } from '../components/common/Loading'
import { formatCurrency, formatDate } from '../utils/formatters'
import { toast } from 'react-toastify'
import DespesaForm from '../components/despesas/DespesaForm'
import ComprovanteViewer from '../components/common/ComprovanteViewer'
import { useAuth } from '../context/AuthContext'
import { useSindicato } from '../context/SindicatoContext'

const Despesas = () => {
  const { isMaster } = useAuth()
  const { empresaIdSelecionada } = useSindicato()
  const [despesas, setDespesas] = useState([])
  const [loading, setLoading] = useState(true)
  const [openForm, setOpenForm] = useState(false)
  const [despesaEditando, setDespesaEditando] = useState(null)
  const [filtroTipo, setFiltroTipo] = useState('')
  const [dataInicio, setDataInicio] = useState('')
  const [dataFim, setDataFim] = useState('')
  const [tipos, setTipos] = useState([])
  const [openComprovante, setOpenComprovante] = useState(false)
  const [comprovanteSelecionado, setComprovanteSelecionado] = useState(null)

  const carregarDespesas = async () => {
    setLoading(true)
    try {
      const filters = {}
      if (filtroTipo) filters.tipo_id = filtroTipo
      if (dataInicio) filters.data_inicio = dataInicio
      if (dataFim) filters.data_fim = dataFim
      // Se for master e tiver empresa selecionada, filtrar por empresa
      if (isMaster() && empresaIdSelecionada) {
        filters.empresa_id = Number(empresaIdSelecionada)
      }
      const data = await despesaService.listar(filters)
      setDespesas(data)
    } catch (error) {
      toast.error('Erro ao carregar despesas')
    } finally {
      setLoading(false)
    }
  }

  const carregarTipos = async () => {
    try {
      const data = await tipoDespesaService.listar()
      setTipos(data)
    } catch (error) {
      console.error('Erro ao carregar tipos:', error)
    }
  }

  useEffect(() => {
    carregarTipos()
  }, [])

  useEffect(() => {
    carregarDespesas()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filtroTipo, dataInicio, dataFim, empresaIdSelecionada])

  // Ouvir mudanças de empresa selecionada via evento customizado
  useEffect(() => {
    const handleEmpresaChanged = () => {
      carregarDespesas()
    }
    window.addEventListener('empresaSelecionadaChanged', handleEmpresaChanged)
    return () => {
      window.removeEventListener('empresaSelecionadaChanged', handleEmpresaChanged)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const handleNovo = () => {
    setDespesaEditando(null)
    setOpenForm(true)
  }

  const handleEditar = (despesa) => {
    setDespesaEditando(despesa)
    setOpenForm(true)
  }

  const handleDeletar = async (id) => {
    const despesa = despesas.find(d => d.id === id)
    const confirmMessage = despesa 
      ? `Deseja realmente excluir a despesa "${despesa.tipo?.nome || 'N/A'}" no valor de ${formatCurrency(despesa.valor)}?`
      : 'Deseja realmente excluir esta despesa?'
    
    if (window.confirm(confirmMessage)) {
      try {
        await despesaService.excluir(id)
        toast.success('Despesa excluída com sucesso')
        carregarDespesas()
      } catch (error) {
        toast.error(error.response?.data?.detail || 'Erro ao excluir despesa')
      }
    }
  }

  const handleSalvar = () => {
    setOpenForm(false)
    setDespesaEditando(null)
    carregarDespesas()
  }

  const handleVerComprovante = (despesa) => {
    if (despesa.comprovante_path) {
      setComprovanteSelecionado({
        path: despesa.comprovante_path,
        nome: despesa.comprovante_nome || 'Comprovante'
      })
      setOpenComprovante(true)
    }
  }

  if (loading) {
    return <Loading />
  }

  return (
    <>
      <Container maxWidth="xl">
        <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
          <Typography variant="h4">Despesas</Typography>
          <Button
            variant="contained"
            startIcon={<Add />}
            onClick={handleNovo}
          >
            Nova Despesa
          </Button>
        </Box>

        <Paper sx={{ p: 2, mb: 2 }}>
          <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
            <TextField
              select
              label="Tipo de Despesa"
              value={filtroTipo}
              onChange={(e) => setFiltroTipo(e.target.value)}
              SelectProps={{ native: true }}
              sx={{ minWidth: 200 }}
            >
              <option value="">Todos</option>
              {tipos.map((tipo) => (
                <option key={tipo.id} value={tipo.id}>
                  {tipo.nome}
                </option>
              ))}
            </TextField>
            <TextField
              label="Data Início"
              type="date"
              value={dataInicio}
              onChange={(e) => setDataInicio(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
            <TextField
              label="Data Fim"
              type="date"
              value={dataFim}
              onChange={(e) => setDataFim(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
            <Button variant="contained" onClick={carregarDespesas}>
              Filtrar
            </Button>
          </Box>
        </Paper>

        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Tipo</TableCell>
                <TableCell>Valor</TableCell>
                <TableCell>Data Pagamento</TableCell>
                <TableCell>Descrição</TableCell>
                <TableCell>Lançado por</TableCell>
                <TableCell align="right">Ações</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {despesas.map((despesa) => (
                <TableRow key={despesa.id}>
                  <TableCell>{despesa.tipo?.nome || 'N/A'}</TableCell>
                  <TableCell>{formatCurrency(despesa.valor)}</TableCell>
                  <TableCell>{formatDate(despesa.data_pagamento)}</TableCell>
                  <TableCell>{despesa.descricao || '-'}</TableCell>
                  <TableCell>{despesa.lancador?.nome || 'N/A'}</TableCell>
                  <TableCell align="right">
                    {despesa.comprovante_path && (
                      <IconButton
                        size="small"
                        onClick={() => handleVerComprovante(despesa)}
                      >
                        <Visibility />
                      </IconButton>
                    )}
                    <IconButton
                      size="small"
                      onClick={() => handleEditar(despesa)}
                      title="Editar despesa"
                    >
                      <Edit />
                    </IconButton>
                    <IconButton
                      size="small"
                      onClick={() => handleDeletar(despesa.id)}
                      title="Excluir despesa"
                      color="error"
                    >
                      <Delete />
                    </IconButton>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Container>

      <Dialog 
        open={openForm}
        onClose={() => {
          setOpenForm(false)
          setDespesaEditando(null)
        }}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          {despesaEditando ? 'Editar Despesa' : 'Nova Despesa'}
        </DialogTitle>
        <DialogContent dividers>
          <Box sx={{ pt: 2 }}>
            <DespesaForm
              key={despesaEditando?.id || 'new'}
              despesa={despesaEditando}
              onSalvar={handleSalvar}
              onCancelar={() => {
                setOpenForm(false)
                setDespesaEditando(null)
              }}
            />
          </Box>
        </DialogContent>
      </Dialog>

      <ComprovanteViewer
        open={openComprovante}
        onClose={() => {
          setOpenComprovante(false)
          setComprovanteSelecionado(null)
        }}
        comprovantePath={comprovanteSelecionado?.path}
        comprovanteNome={comprovanteSelecionado?.nome}
      />
    </>
  )
}

export default Despesas

