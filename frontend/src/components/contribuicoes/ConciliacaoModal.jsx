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
  Divider,
} from '@mui/material'
import { contribuicaoService } from '../../services/contribuicaoService'
import { toast } from 'react-toastify'

const fmtMoney = (v) => {
  const n = Number(v)
  if (Number.isNaN(n)) return v
  return n.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
}

/** ISO date YYYY-MM-DD + N meses (calendário) */
function addMonthsIso(isoDateStr, monthsToAdd) {
  if (!isoDateStr || typeof isoDateStr !== 'string') return ''
  const [y, m, d] = isoDateStr.split('-').map(Number)
  if (!y || !m || !d) return ''
  const dt = new Date(y, m - 1 + monthsToAdd, d)
  const pad = (n) => String(n).padStart(2, '0')
  return `${dt.getFullYear()}-${pad(dt.getMonth() + 1)}-${pad(dt.getDate())}`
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
  const [recorrenciaAtiva, setRecorrenciaAtiva] = useState(false)
  const [totalParcelas, setTotalParcelas] = useState(2)
  /** vencimentos parcelas 2..N (strings YYYY-MM-DD) */
  const [vencimentosFuturos, setVencimentosFuturos] = useState([])

  const jaVinculada = Boolean(contribuicao?.conta_receber_id)
  const campanhaId = contribuicao?.campanha_evento_id
  const dataPagamento = contribuicao?.data_pagamento
  const valorContrib = contribuicao?.valor

  useEffect(() => {
    if (!open || !contribuicao) return
    setStatus('aprovado')
    setObservacoes('')
    setOmitirFinanceiro(false)
    setModoTitulo('existente')
    setParcelaSelecionada('')
    setParcelas([])
    setRecorrenciaAtiva(false)
    setTotalParcelas(2)
    setVencimentosFuturos([])
  }, [open, contribuicao?.id])

  // Ajusta tamanho do array de vencimentos quando total de parcelas muda
  useEffect(() => {
    if (!recorrenciaAtiva) return
    const n = Math.max(2, Math.min(120, Number(totalParcelas) || 2))
    const need = n - 1
    setVencimentosFuturos((prev) => {
      const next = [...prev]
      while (next.length < need) next.push('')
      if (next.length > need) next.length = need
      return next
    })
  }, [recorrenciaAtiva, totalParcelas])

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

  const handlePreencherMensal = () => {
    if (!dataPagamento) {
      toast.error('Contribuição sem data de pagamento')
      return
    }
    const base =
      typeof dataPagamento === 'string'
        ? dataPagamento.slice(0, 10)
        : new Date(dataPagamento).toISOString().slice(0, 10)
    const need = Math.max(0, Number(totalParcelas) - 1)
    const out = []
    for (let k = 1; k <= need; k += 1) {
      out.push(addMonthsIso(base, k))
    }
    setVencimentosFuturos(out)
    toast.success('Vencimentos sugeridos (mensal a partir da data de pagamento)')
  }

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
        recorrencia_ativa: false,
        total_parcelas_titulo: 1,
        vencimentos_demais_parcelas: [],
      }
    }
    if (omitirFinanceiro) {
      return {
        ...base,
        omitir_movimentacao_contas_receber: true,
        criar_novo_titulo_contas_receber: false,
        recorrencia_ativa: false,
        total_parcelas_titulo: 1,
        vencimentos_demais_parcelas: [],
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
        recorrencia_ativa: false,
        total_parcelas_titulo: 1,
        vencimentos_demais_parcelas: [],
      }
    }
    if (!campanhaId) {
      toast.error('Defina campanha/evento na contribuição para gerar novo título')
      return null
    }

    if (recorrenciaAtiva) {
      const tp = Math.max(2, Math.min(120, Number(totalParcelas) || 2))
      const need = tp - 1
      const datas = vencimentosFuturos.slice(0, need)
      for (let i = 0; i < need; i += 1) {
        if (!datas[i] || String(datas[i]).trim() === '') {
          toast.error(`Informe o vencimento da parcela ${i + 2}`)
          return null
        }
      }
      return {
        ...base,
        criar_novo_titulo_contas_receber: true,
        omitir_movimentacao_contas_receber: false,
        recorrencia_ativa: true,
        total_parcelas_titulo: tp,
        vencimentos_demais_parcelas: datas,
      }
    }

    return {
      ...base,
      criar_novo_titulo_contas_receber: true,
      omitir_movimentacao_contas_receber: false,
      recorrencia_ativa: false,
      total_parcelas_titulo: 1,
      vencimentos_demais_parcelas: [],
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
      if (typeof d === 'string') {
        toast.error(d)
      } else if (Array.isArray(d)) {
        toast.error(d.map((x) => x.msg || x).join(' '))
      } else {
        toast.error('Erro ao conciliar contribuição')
      }
    } finally {
      setLoading(false)
    }
  }

  if (!contribuicao) return null

  const mostrarFinanceiro =
    status === 'aprovado' && !jaVinculada

  const dataPgLabel =
    dataPagamento &&
    (typeof dataPagamento === 'string'
      ? dataPagamento.slice(0, 10)
      : new Date(dataPagamento).toLocaleDateString('pt-BR'))

  return (
    <Dialog open={open} onClose={onClose} maxWidth="md" fullWidth>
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
                      onChange={(e) => {
                        setModoTitulo(e.target.value)
                        setRecorrenciaAtiva(false)
                      }}
                    >
                      <FormControlLabel
                        value="existente"
                        control={<Radio />}
                        label="Vincular parcela em aberto"
                      />
                      <FormControlLabel
                        value="novo"
                        control={<Radio />}
                        label="Criar novo título e baixar no ato (1ª parcela)"
                        disabled={!campanhaId}
                      />
                    </RadioGroup>
                  </FormControl>

                  {modoTitulo === 'novo' && campanhaId && (
                    <Box sx={{ mt: 2, p: 2, border: '1px solid', borderColor: 'divider', borderRadius: 1 }}>
                      <Typography variant="subtitle2" gutterBottom>
                        Novo título
                      </Typography>
                      <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                        Valor por parcela: <strong>{fmtMoney(valorContrib)}</strong> (mesmo valor da
                        contribuição). A <strong>1ª parcela</strong> usa a data de pagamento{' '}
                        {dataPgLabel ? `(${dataPgLabel})` : ''} e recebe a baixa desta conciliação.
                      </Typography>
                      <FormGroup>
                        <FormControlLabel
                          control={
                            <Checkbox
                              checked={recorrenciaAtiva}
                              onChange={(e) => setRecorrenciaAtiva(e.target.checked)}
                            />
                          }
                          label="Haverá recorrência (demais parcelas futuras)"
                        />
                      </FormGroup>
                      {recorrenciaAtiva && (
                        <>
                          <TextField
                            margin="dense"
                            label="Total de parcelas do título"
                            type="number"
                            fullWidth
                            inputProps={{ min: 2, max: 120 }}
                            value={totalParcelas}
                            onChange={(e) =>
                              setTotalParcelas(
                                Math.max(2, Math.min(120, Number(e.target.value) || 2))
                              )
                            }
                            helperText="Inclui a 1ª (baixada agora) e as futuras em aberto."
                          />
                          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, mt: 1, alignItems: 'center' }}>
                            <Button
                              variant="outlined"
                              size="small"
                              onClick={handlePreencherMensal}
                              disabled={!dataPagamento}
                            >
                              Preencher vencimentos (mensal)
                            </Button>
                            <Typography variant="caption" color="text.secondary">
                              Sugere cada vencimento +1 mês a partir da data de pagamento.
                            </Typography>
                          </Box>
                          <Divider sx={{ my: 2 }} />
                          <Typography variant="subtitle2" gutterBottom>
                            Vencimentos das parcelas futuras (2 a {totalParcelas})
                          </Typography>
                          {Array.from({ length: Math.max(0, Number(totalParcelas) - 1) }).map(
                            (_, idx) => (
                              <TextField
                                key={idx}
                                margin="dense"
                                fullWidth
                                type="date"
                                label={`Parcela ${idx + 2} — vencimento`}
                                InputLabelProps={{ shrink: true }}
                                value={vencimentosFuturos[idx] || ''}
                                onChange={(e) => {
                                  const v = [...vencimentosFuturos]
                                  v[idx] = e.target.value
                                  setVencimentosFuturos(v)
                                }}
                                sx={{ mb: 1 }}
                              />
                            )
                          )}
                        </>
                      )}
                    </Box>
                  )}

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
