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
  Box,
  Typography,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
} from '@mui/material'
import { Add, Visibility, Receipt } from '@mui/icons-material'
import { contribuicaoService } from '../services/contribuicaoService'
import { Loading } from '../components/common/Loading'
import { formatCurrency, formatDate } from '../utils/formatters'
import { CONTRIB_STATUS_LABELS, CONTRIB_STATUS_COLORS, CONTRIB_STATUS } from '../utils/constants'
import { toast } from 'react-toastify'
import ContribuicaoForm from '../components/contribuicoes/ContribuicaoForm'
import ComprovanteViewer from '../components/common/ComprovanteViewer'

const MinhasContribuicoes = () => {
  const [contribuicoes, setContribuicoes] = useState([])
  const [loading, setLoading] = useState(true)
  const [openForm, setOpenForm] = useState(false)
  const [openComprovante, setOpenComprovante] = useState(false)
  const [comprovanteSelecionado, setComprovanteSelecionado] = useState(null)

  const carregarContribuicoes = async () => {
    setLoading(true)
    try {
      const data = await contribuicaoService.listarMinhas()
      setContribuicoes(data)
    } catch (error) {
      toast.error('Erro ao carregar contribuições')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    carregarContribuicoes()
  }, [])

  const handleNova = () => {
    setOpenForm(true)
  }

  const handleSalvar = () => {
    setOpenForm(false)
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

  const handleBaixarRecibo = async (contribuicao) => {
    try {
      await contribuicaoService.baixarRecibo(contribuicao.id)
      toast.success('Recibo baixado com sucesso!')
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao baixar recibo')
      console.error('Erro ao baixar recibo:', error)
    }
  }


  if (loading) {
    return <Loading />
  }

  return (
    <Container maxWidth="xl">
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
        <Typography variant="h4">Minhas Contribuições</Typography>
        <Button
          variant="contained"
          startIcon={<Add />}
          onClick={handleNova}
        >
          Nova Contribuição
        </Button>
      </Box>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Categoria</TableCell>
              <TableCell>Campanha/Evento</TableCell>
              <TableCell>Conta a receber</TableCell>
              <TableCell>Valor</TableCell>
              <TableCell>Data Pagamento</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Observações</TableCell>
              <TableCell align="right">Ações</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {contribuicoes.length === 0 && (
              <TableRow>
                <TableCell colSpan={8} align="center">
                  <Typography variant="body2" color="text.secondary" sx={{ py: 3 }}>
                    Nenhuma contribuição registrada. Use &quot;Nova Contribuição&quot; para incluir.
                  </Typography>
                </TableCell>
              </TableRow>
            )}
            {contribuicoes.map((contrib) => (
              <TableRow key={contrib.id}>
                <TableCell>{contrib.categoria?.nome || 'N/A'}</TableCell>
                <TableCell>{contrib.campanha_evento?.nome || '—'}</TableCell>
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
                <TableCell>{contrib.observacoes || '-'}</TableCell>
                <TableCell align="right">
                  <Box sx={{ display: 'flex', gap: 1, justifyContent: 'flex-end' }}>
                    {contrib.comprovante_path && (
                      <IconButton
                        size="small"
                        onClick={() => handleVerComprovante(contrib)}
                        title="Ver Comprovante"
                      >
                        <Visibility />
                      </IconButton>
                    )}
                    {contrib.status === CONTRIB_STATUS.APROVADO && (
                      <IconButton
                        size="small"
                        onClick={() => handleBaixarRecibo(contrib)}
                        title="Baixar Recibo"
                        color="primary"
                      >
                        <Receipt />
                      </IconButton>
                    )}
                  </Box>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      <Dialog 
        open={openForm} 
        onClose={() => setOpenForm(false)} 
        maxWidth="md" 
        fullWidth
        PaperProps={{
          sx: { position: 'relative', zIndex: 1300 }
        }}
      >
        <DialogTitle>Nova Contribuição</DialogTitle>
        <DialogContent sx={{ pt: 2 }}>
          {openForm && (
            <ContribuicaoForm
              key="new-contribuicao"
              onSalvar={handleSalvar}
              onCancelar={() => setOpenForm(false)}
            />
          )}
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

    </Container>
  )
}

export default MinhasContribuicoes

