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
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  MenuItem,
  FormControl,
  InputLabel,
  Select,
} from '@mui/material'
import { Visibility, Check, Close, Delete, Add, Edit } from '@mui/icons-material'
import { contribuicaoService } from '../services/contribuicaoService'
import { campanhaEventoService } from '../services/campanhaEventoService'
import { Loading } from '../components/common/Loading'
import { formatCurrency, formatDate } from '../utils/formatters'
import { CONTRIB_STATUS_LABELS, CONTRIB_STATUS_COLORS } from '../utils/constants'
import { toast } from 'react-toastify'
import { useAuth } from '../context/AuthContext'
import { useSindicato } from '../context/SindicatoContext'
import ConciliacaoModal from '../components/contribuicoes/ConciliacaoModal'
import ComprovanteViewer from '../components/common/ComprovanteViewer'
import ContribuicaoForm from '../components/contribuicoes/ContribuicaoForm'

const Contribuicoes = () => {
  const { isMaster, user } = useAuth()
  const isAdminOrMaster = () => {
    if (isMaster()) return true
    return user?.tipo_usuario === 'admin' || user?.tipo_usuario_str === 'admin'
  }
  const { empresaIdSelecionada } = useSindicato()
  const [contribuicoes, setContribuicoes] = useState([])
  const [loading, setLoading] = useState(true)
  const [filtroStatus, setFiltroStatus] = useState('')
  const [filtroCampanha, setFiltroCampanha] = useState('')
  const [campanhas, setCampanhas] = useState([])
  const [openConciliacao, setOpenConciliacao] = useState(false)
  const [contribuicaoSelecionada, setContribuicaoSelecionada] = useState(null)
  const [openComprovante, setOpenComprovante] = useState(false)
  const [comprovanteSelecionado, setComprovanteSelecionado] = useState(null)
  const [openForm, setOpenForm] = useState(false)
  const [openFormEdicao, setOpenFormEdicao] = useState(false)
  const [contribuicaoParaEditar, setContribuicaoParaEditar] = useState(null)

  const carregarCampanhas = async () => {
    try {
      const empresaId = (isMaster() && empresaIdSelecionada) ? Number(empresaIdSelecionada) : null
      const data = await campanhaEventoService.listarAtivas(empresaId)
      setCampanhas(data || [])
    } catch (error) {
      console.error('Erro ao carregar campanhas:', error)
    }
  }

  const carregarContribuicoes = async () => {
    setLoading(true)
    try {
      const filters = {}
      if (filtroStatus) filters.status_filter = filtroStatus
      if (filtroCampanha) filters.campanha_evento_id = Number(filtroCampanha)
      // Se for master e tiver empresa selecionada, filtrar por empresa
      if (isMaster()) {
        if (empresaIdSelecionada) {
          filters.empresa_id = Number(empresaIdSelecionada)
        }
      }
      const data = await contribuicaoService.listar(filters)
      setContribuicoes(data)
    } catch (error) {
      console.error('Erro ao carregar contribuições:', error)
      toast.error('Erro ao carregar contribuições')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (isMaster() && !empresaIdSelecionada) {
      return
    }
    carregarCampanhas()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [empresaIdSelecionada])

  useEffect(() => {
    // Se for master mas ainda não tem empresa selecionada, aguardar
    if (isMaster() && !empresaIdSelecionada) {
      return
    }
    carregarContribuicoes()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filtroStatus, filtroCampanha, empresaIdSelecionada])

  // Ouvir mudanças de empresa selecionada via evento customizado
  useEffect(() => {
    const handleEmpresaChanged = () => {
      carregarContribuicoes()
    }
    window.addEventListener('empresaSelecionadaChanged', handleEmpresaChanged)
    return () => {
      window.removeEventListener('empresaSelecionadaChanged', handleEmpresaChanged)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const handleConciliar = async (contribuicao) => {
    try {
      const completa = await contribuicaoService.buscar(contribuicao.id)
      setContribuicaoSelecionada(completa)
      setOpenConciliacao(true)
    } catch (error) {
      console.error('Erro ao carregar contribuição:', error)
      toast.error('Erro ao abrir conciliação')
    }
  }

  const handleConciliacaoSalva = () => {
    setOpenConciliacao(false)
    carregarContribuicoes()
  }

  const handleVerComprovante = (contribuicao) => {
    if (contribuicao.comprovante_path) {
      setComprovanteSelecionado({
        path: contribuicao.comprovante_path,
        nome: contribuicao.comprovante_nome || 'Comprovante'
      })
      setOpenComprovante(true)
    }
  }

  const handleEditar = async (contribuicao) => {
    try {
      // Buscar dados completos da contribuição
      const contribuicaoCompleta = await contribuicaoService.buscar(contribuicao.id)
      setContribuicaoParaEditar(contribuicaoCompleta)
      setOpenFormEdicao(true)
    } catch (error) {
      console.error('Erro ao carregar contribuição:', error)
      toast.error('Erro ao carregar dados da contribuição')
    }
  }

  const handleExcluir = async (contribuicao) => {
    const confirmMessage = `Deseja realmente excluir a contribuição de ${contribuicao.usuario?.nome || 'N/A'} no valor de ${formatCurrency(contribuicao.valor)}?`
    
    if (window.confirm(confirmMessage)) {
      try {
        await contribuicaoService.excluir(contribuicao.id)
        toast.success('Contribuição excluída com sucesso')
        carregarContribuicoes()
      } catch (error) {
        toast.error(error.response?.data?.detail || 'Erro ao excluir contribuição')
      }
    }
  }

  if (loading) {
    return <Loading />
  }

  return (
    <Container maxWidth="xl">
      <Typography variant="h4" gutterBottom>
        Contribuições
      </Typography>

      <Paper sx={{ p: 2, mb: 2 }}>
        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center', justifyContent: 'space-between' }}>
          <Box sx={{ display: 'flex', gap: 2 }}>
            <TextField
              select
              label="Filtro Status"
              value={filtroStatus}
              onChange={(e) => setFiltroStatus(e.target.value)}
              SelectProps={{ native: true }}
              sx={{ minWidth: 200 }}
            >
              <option value="">Todos</option>
              <option value="pendente">Pendente</option>
              <option value="aprovado">Aprovado</option>
              <option value="reprovado">Reprovado</option>
            </TextField>
            <FormControl sx={{ minWidth: 200 }}>
              <InputLabel>Campanha/Evento</InputLabel>
              <Select
                value={filtroCampanha}
                label="Campanha/Evento"
                onChange={(e) => setFiltroCampanha(e.target.value)}
              >
                <MenuItem value="">
                  <em>Todas as Campanhas</em>
                </MenuItem>
                {campanhas.map((campanha) => (
                  <MenuItem key={campanha.id} value={campanha.id.toString()}>
                    {campanha.nome} {campanha.is_padrao ? '(Padrão)' : ''}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
            <Button variant="contained" onClick={carregarContribuicoes}>
              Filtrar
            </Button>
          </Box>
          <Button
            variant="contained"
            startIcon={<Add />}
            onClick={() => setOpenForm(true)}
          >
            Nova Contribuição
          </Button>
        </Box>
      </Paper>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Usuário</TableCell>
              <TableCell>Categoria</TableCell>
              <TableCell>Campanha/Evento</TableCell>
              <TableCell>Conta a receber</TableCell>
              <TableCell>Valor</TableCell>
              <TableCell>Data Pagamento</TableCell>
              <TableCell>Status</TableCell>
              <TableCell align="right">Ações</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {contribuicoes.map((contrib) => (
              <TableRow key={contrib.id}>
                <TableCell>{contrib.usuario?.nome || 'N/A'}</TableCell>
                <TableCell>{contrib.categoria?.nome || 'N/A'}</TableCell>
                <TableCell>{contrib.campanha_evento?.nome || 'N/A'}</TableCell>
                <TableCell>
                  {contrib.conta_receber ? (
                    <Typography variant="body2" component="span" title={contrib.conta_receber.documento_numero}>
                      {contrib.conta_receber.documento_numero} ({contrib.conta_receber.parcela_numero}/
                      {contrib.conta_receber.total_parcelas})
                    </Typography>
                  ) : (
                    <Typography variant="body2" color="text.secondary">
                      —
                    </Typography>
                  )}
                </TableCell>
                <TableCell>{formatCurrency(contrib.valor)}</TableCell>
                <TableCell>{formatDate(contrib.data_pagamento)}</TableCell>
                <TableCell>
                  <Chip
                    label={CONTRIB_STATUS_LABELS[contrib.status]}
                    color={CONTRIB_STATUS_COLORS[contrib.status]}
                    size="small"
                  />
                </TableCell>
                <TableCell align="right">
                  {contrib.comprovante_path && (
                    <IconButton
                      size="small"
                      onClick={() => handleVerComprovante(contrib)}
                      title="Visualizar comprovante"
                    >
                      <Visibility />
                    </IconButton>
                  )}
                  {isAdminOrMaster() && (
                    <IconButton
                      size="small"
                      onClick={() => handleEditar(contrib)}
                      title="Editar categoria e campanha"
                      color="primary"
                    >
                      <Edit />
                    </IconButton>
                  )}
                  {contrib.status === 'pendente' && (
                    <IconButton
                      size="small"
                      onClick={() => handleConciliar(contrib)}
                      title="Conciliar contribuição"
                      color="success"
                    >
                      <Check />
                    </IconButton>
                  )}
                  <IconButton
                    size="small"
                    onClick={() => handleExcluir(contrib)}
                    title="Excluir contribuição"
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

      <ConciliacaoModal
        open={openConciliacao}
        contribuicao={contribuicaoSelecionada}
        onClose={() => setOpenConciliacao(false)}
        onSalvar={handleConciliacaoSalva}
      />

      <ComprovanteViewer
        open={openComprovante}
        onClose={() => {
          setOpenComprovante(false)
          setComprovanteSelecionado(null)
        }}
        comprovantePath={comprovanteSelecionado?.path}
        comprovanteNome={comprovanteSelecionado?.nome}
      />

      <Dialog
        open={openForm}
        onClose={() => setOpenForm(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>Nova Contribuição</DialogTitle>
        <DialogContent>
          <ContribuicaoForm
            allowSelectUser={true}
            onSalvar={() => {
              setOpenForm(false)
              carregarContribuicoes()
            }}
            onCancelar={() => setOpenForm(false)}
          />
        </DialogContent>
      </Dialog>

      <Dialog
        open={openFormEdicao}
        onClose={() => {
          setOpenFormEdicao(false)
          setContribuicaoParaEditar(null)
        }}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>Editar Contribuição - Categoria e Campanha</DialogTitle>
        <DialogContent>
          {contribuicaoParaEditar && (
            <ContribuicaoForm
              contribuicao={contribuicaoParaEditar}
              modoEdicao={true}
              allowSelectUser={false}
              onSalvar={() => {
                setOpenFormEdicao(false)
                setContribuicaoParaEditar(null)
                carregarContribuicoes()
              }}
              onCancelar={() => {
                setOpenFormEdicao(false)
                setContribuicaoParaEditar(null)
              }}
            />
          )}
        </DialogContent>
      </Dialog>
    </Container>
  )
}

export default Contribuicoes

