import React, { useState, useEffect } from 'react'
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  RadioGroup,
  FormControlLabel,
  Radio,
  FormControl,
  FormLabel,
  Box,
  Checkbox,
  FormGroup,
  InputLabel,
  Select,
  MenuItem,
  Typography,
  Alert,
  CircularProgress,
} from '@mui/material'
import { contribuicaoService } from '../../services/contribuicaoService'
import { toast } from 'react-toastify'

const fmtMoney = (v) => {
  const n = Number(v)
  if (Number.isNaN(n)) return v
  return n.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
}

const ConciliacaoModal = ({ open, contribuicao, onClose, onSalvar }) => {
  const [status, setStatus] = useState('aprovado')
  const [observacoes, setObservacoes] = useState('')
  const [loading, setLoading] = useState(false)
  const [parcelas, setParcelas] = useState([])
  const [loadingParcelas, setLoadingParcelas] = useState(false)
  const [omitirFinanceiro, setOmitirFinanceiro] = useState(false)
  /** 'existente' | 'novo' — só quando não há vínculo e não omitir */
  const [modoTitulo, setModoTitulo] = useState('existente')
  const [parcelaSelecionada, setParcelaSelecionada] = useState('')

  const jaVinculada = Boolean(contribuicao?.conta_receber_id)
  const campanhaId = contribuicao?.campanha_evento_id

  useEffect(() => {
    if (!open || !contribuicao) return
    setStatus('aprovado')
    setObservacoes('')
    setOmitirFinanceiro(false)
    setModoTitulo('existente')
    setParcelaSelecionada('')
    setParcelas([])
  }, [open, contribuicao?.id])

  useEffect(() => {
    if (!open || !contribuicao || jaVinculada || !campanhaId || status !== 'aprovado') {
      return
    }
    let cancelled = false
    setLoadingParcelas(true)
    contribuicaoService
      .listarContasReceberParaVinculo({
        campanha_evento_id: campanhaId,
        usuario_id: contribuicao.usuario_id,
      })
      .then((data) => {
        if (!cancelled) setParcelas(Array.isArray(data) ? data : [])
      })
      .catch(() => {
        if (!cancelled) {
          setParcelas([])
          toast.error('Não foi possível carregar parcelas em aberto para vínculo')
        }
      })
      .finally(() => {
        if (!cancelled) setLoadingParcelas(false)
      })
    return () => {
      cancelled = true
    }
  }, [open, contribuicao, jaVinculada, campanhaId, status])

  const montarPayload = () => {
    const base = {
      status,
      observacoes: observacoes?.trim() ? observacoes.trim() : null,
    }
    if (status === 'reprovado') return base

    if (jaVinculada) {
      return {
        ...base,
        omitir_movimentacao_contas_receber: false,
        criar_novo_titulo_contas_receber: false,
      }
    }
    if (omitirFinanceiro) {
      return {
        ...base,
        omitir_movimentacao_contas_receber: true,
        criar_novo_titulo_contas_receber: false,
      }
    }
    if (modoTitulo === 'existente') {
      if (!parcelaSelecionada) {
        toast.error('Selecione uma parcela em aberto ou escolha criar novo título')
        return null
      }
      return {
        ...base,
        conta_receber_id: Number(parcelaSelecionada),
        criar_novo_titulo_contas_receber: false,
        omitir_movimentacao_contas_receber: false,
      }
    }
    if (!campanhaId) {
      toast.error('Defina campanha/evento na contribuição para gerar novo título')
      return null
    }
    return {
      ...base,
      criar_novo_titulo_contas_receber: true,
      omitir_movimentacao_contas_receber: false,
    }
  }

  const handleSalvar = async () => {
    if (status === 'reprovado' && !observacoes.trim()) {
      toast.error('Observações são obrigatórias ao reprovar')
      return
    }

    const payload = montarPayload()
    if (!payload) return

    setLoading(true)
    try {
      await contribuicaoService.conciliar(contribuicao.id, payload)
      toast.success('Contribuição conciliada com sucesso')
      onSalvar()
    } catch (error) {
      const d = error.response?.data?.detail
      toast.error(typeof d === 'string' ? d : 'Erro ao conciliar contribuição')
    } finally {
      setLoading(false)
    }
  }

  if (!contribuicao) return null

  const mostrarFinanceiro =
    status === 'aprovado' && !jaVinculada

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>Conciliar Contribuição</DialogTitle>
      <DialogContent>
        <Box sx={{ mt: 2 }}>
          <FormControl component="fieldset">
            <FormLabel component="legend">Status</FormLabel>
            <RadioGroup
              value={status}
              onChange={(e) => setStatus(e.target.value)}
            >
              <FormControlLabel
                value="aprovado"
                control={<Radio />}
                label="Aprovar"
              />
              <FormControlLabel
                value="reprovado"
                control={<Radio />}
                label="Reprovar"
              />
            </RadioGroup>
          </FormControl>

          {status === 'aprovado' && jaVinculada && (
            <Alert severity="info" sx={{ mt: 2 }}>
              Esta contribuição já possui parcela de contas a receber vinculada; na
              aprovação será registrada a baixa nessa parcela e o recibo trará a
              referência ao título.
            </Alert>
          )}

          {mostrarFinanceiro && (
            <Box sx={{ mt: 2 }}>
              <FormGroup>
                <FormControlLabel
                  control={
                    <Checkbox
                      checked={omitirFinanceiro}
                      onChange={(e) => setOmitirFinanceiro(e.target.checked)}
                    />
                  }
                  label="Aprovar sem movimentar contas a receber"
                />
              </FormGroup>
              {!omitirFinanceiro && (
                <>
                  {!campanhaId && (
                    <Alert severity="warning" sx={{ mt: 1 }}>
                      Sem campanha/evento: só é possível vincular parcela existente ou
                      aprovar sem movimentação financeira.
                    </Alert>
                  )}
                  <FormControl component="fieldset" sx={{ mt: 2 }} fullWidth>
                    <FormLabel component="legend">Contas a receber</FormLabel>
                    <RadioGroup
                      value={modoTitulo}
                      onChange={(e) => setModoTitulo(e.target.value)}
                    >
                      <FormControlLabel
                        value="existente"
                        control={<Radio />}
                        label="Vincular parcela em aberto"
                      />
                      <FormControlLabel
                        value="novo"
                        control={<Radio />}
                        label="Criar novo título (1 parcela) e baixar no ato"
                        disabled={!campanhaId}
                      />
                    </RadioGroup>
                  </FormControl>
                  {modoTitulo === 'existente' && (
                    <FormControl fullWidth sx={{ mt: 2 }} disabled={loadingParcelas}>
                      <InputLabel id="parcela-select-label">Parcela</InputLabel>
                      <Select
                        labelId="parcela-select-label"
                        value={parcelaSelecionada}
                        label="Parcela"
                        onChange={(e) => setParcelaSelecionada(e.target.value)}
                        displayEmpty
                        renderValue={(v) => {
                          if (loadingParcelas) return 'Carregando…'
                          if (!v) return 'Selecione…'
                          const p = parcelas.find((x) => String(x.id) === String(v))
                          return p
                            ? `${p.documento_numero} — ${p.parcela_numero}/${p.total_parcelas}`
                            : v
                        }}
                      >
                        {!loadingParcelas &&
                          parcelas.map((p) => (
                            <MenuItem key={p.id} value={String(p.id)}>
                              {p.documento_numero} — {p.parcela_numero}/{p.total_parcelas}{' '}
                              — {fmtMoney(p.valor_aberto)} em aberto (venc.{' '}
                              {p.data_vencimento
                                ? new Date(p.data_vencimento).toLocaleDateString('pt-BR')
                                : '—'}
                              )
                            </MenuItem>
                          ))}
                      </Select>
                      {loadingParcelas && (
                        <Box sx={{ display: 'flex', alignItems: 'center', mt: 1, gap: 1 }}>
                          <CircularProgress size={18} />
                          <Typography variant="caption">Carregando parcelas…</Typography>
                        </Box>
                      )}
                      {!loadingParcelas && parcelas.length === 0 && (
                        <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
                          Nenhuma parcela em aberto para esta campanha. Use &quot;Criar novo
                          título&quot; ou aprove sem movimentação.
                        </Typography>
                      )}
                    </FormControl>
                  )}
                </>
              )}
            </Box>
          )}

          <TextField
            fullWidth
            label="Observações"
            multiline
            rows={4}
            value={observacoes}
            onChange={(e) => setObservacoes(e.target.value)}
            required={status === 'reprovado'}
            helperText={
              status === 'reprovado'
                ? 'Observações são obrigatórias ao reprovar'
                : ''
            }
            sx={{ mt: 2 }}
          />
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancelar</Button>
        <Button
          variant="contained"
          onClick={handleSalvar}
          disabled={loading}
        >
          {loading ? 'Salvando...' : 'Salvar'}
        </Button>
      </DialogActions>
    </Dialog>
  )
}

export default ConciliacaoModal
