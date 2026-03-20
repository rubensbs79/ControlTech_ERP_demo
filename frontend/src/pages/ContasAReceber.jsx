import React, { useEffect, useMemo, useState } from 'react'
import {
  Alert,
  Autocomplete,
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from '@mui/material'
import { toast } from 'react-toastify'
import { contaReceberService } from '../services/contaReceberService'
import { usuarioService } from '../services/usuarioService'
import { campanhaEventoService } from '../services/campanhaEventoService'
import { formatCurrency, formatDate } from '../utils/formatters'
import { useAuth } from '../context/AuthContext'

/** Valores enviados à API (backend compara em minúsculas, exceto equivalência pago/liquidada) */
const OPCOES_SITUACAO_FILTRO = [
  { value: 'pendente', label: 'Pendente' },
  { value: 'parcial', label: 'Parcial' },
  { value: 'vencido', label: 'Vencido' },
  { value: 'Liquidada', label: 'Liquidada' },
]

const formatApiDetail = (detail, fallback) => {
  if (detail == null) return fallback
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail.map((d) => (d.msg ? `${d.loc?.join?.('.') || ''}: ${d.msg}`.trim() : JSON.stringify(d))).join(' ')
  }
  return fallback
}

const ContasAReceber = () => {
  const { user } = useAuth()
  const [loading, setLoading] = useState(true)
  const [contas, setContas] = useState([])
  const [usuarios, setUsuarios] = useState([])
  const [campanhas, setCampanhas] = useState([])

  const [valorTotal, setValorTotal] = useState('')
  const [quantidadeParcelas, setQuantidadeParcelas] = useState('1')
  const [primeiroVencimento, setPrimeiroVencimento] = useState('')
  const [clienteUsuarioId, setClienteUsuarioId] = useState('')
  const [campanhaEventoId, setCampanhaEventoId] = useState('')
  const [jurosValor, setJurosValor] = useState('')
  const [multaValor, setMultaValor] = useState('')
  const [descontoValor, setDescontoValor] = useState('')
  const [acrescimoValor, setAcrescimoValor] = useState('')
  const [error, setError] = useState('')

  const [filtroDocumento, setFiltroDocumento] = useState('')
  const [filtroSituacao, setFiltroSituacao] = useState(null)
  const [filtroGrupo, setFiltroGrupo] = useState('')
  const [filtroCliente, setFiltroCliente] = useState(null)
  const [filtroCampanha, setFiltroCampanha] = useState(null)
  const [filtroInicio, setFiltroInicio] = useState('')
  const [filtroFim, setFiltroFim] = useState('')

  const [openRecebimento, setOpenRecebimento] = useState(false)
  const [contaSelecionada, setContaSelecionada] = useState(null)
  const [valorRecebido, setValorRecebido] = useState('')
  const [dataRecebimento, setDataRecebimento] = useState('')
  const [salvandoRecebimento, setSalvandoRecebimento] = useState(false)

  const [openRenegociacao, setOpenRenegociacao] = useState(false)
  const [grupoRenegociacao, setGrupoRenegociacao] = useState('')
  const [renegociacaoParcelas, setRenegociacaoParcelas] = useState('3')
  const [renegociacaoPrimeiroVencimento, setRenegociacaoPrimeiroVencimento] = useState('')
  const [renegociacaoJuros, setRenegociacaoJuros] = useState('')
  const [renegociacaoMulta, setRenegociacaoMulta] = useState('')
  const [renegociacaoDesconto, setRenegociacaoDesconto] = useState('')
  const [renegociacaoAcrescimo, setRenegociacaoAcrescimo] = useState('')
  const [previewRenegociacao, setPreviewRenegociacao] = useState(null)

  const carregar = async () => {
    setLoading(true)
    try {
      const data = await contaReceberService.listar({
        documento_numero: filtroDocumento || undefined,
        situacao_financeira: filtroSituacao?.value || undefined,
        cliente_usuario_id: filtroCliente?.id || undefined,
        campanha_evento_id: filtroCampanha?.id || undefined,
        parcelamento_grupo_id: filtroGrupo || undefined,
        data_vencimento_inicio: filtroInicio || undefined,
        data_vencimento_fim: filtroFim || undefined,
      })
      setContas(data || [])
    } catch (e) {
      toast.error('Erro ao carregar contas a receber')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    carregar()
  }, [filtroDocumento, filtroSituacao?.value, filtroCliente, filtroCampanha, filtroGrupo, filtroInicio, filtroFim])

  useEffect(() => {
    const eid = user?.empresa_id != null ? user.empresa_id : undefined
    usuarioService.listar(0, 100, null, eid).then(setUsuarios).catch(() => {})
  }, [user?.empresa_id])

  useEffect(() => {
    const carregarCampanhas = async () => {
      try {
        const empresaId = user?.empresa_id != null ? user.empresa_id : undefined
        const data = await campanhaEventoService.listarAtivas(empresaId)
        setCampanhas(data || [])
      } catch (e) {
        toast.error('Erro ao carregar campanhas')
      }
    }
    carregarCampanhas()
  }, [user?.empresa_id, user?.id])

  const campanhasNoFiltro = useMemo(() => {
    let list = campanhas
    const ue = user?.empresa_id
    if (ue != null) list = list.filter((c) => c.empresa_id === ue)
    const eid = filtroCliente?.empresa_id
    if (eid != null) list = list.filter((c) => c.empresa_id === eid)
    return list
  }, [campanhas, filtroCliente, user?.empresa_id])

  const campanhasNoFormulario = useMemo(() => {
    const ue = user?.empresa_id
    if (ue == null) return campanhas
    return campanhas.filter((c) => c.empresa_id === ue)
  }, [campanhas, user?.empresa_id])

  useEffect(() => {
    setCampanhaEventoId((prev) => {
      if (!prev) return prev
      const ok = campanhasNoFormulario.some((c) => String(c.id) === String(prev))
      return ok ? prev : ''
    })
  }, [campanhasNoFormulario])

  useEffect(() => {
    setFiltroCampanha((prev) => {
      if (!prev) return prev
      const ok = campanhasNoFiltro.some((c) => c.id === prev.id)
      return ok ? prev : null
    })
  }, [campanhasNoFiltro])

  const handleCriar = async () => {
    setError('')
    if (user?.empresa_id == null) {
      setError('É necessário estar com uma empresa definida no login para gerar contas a receber.')
      return
    }
    if (!valorTotal || !primeiroVencimento || !quantidadeParcelas || !clienteUsuarioId) {
      setError('Preencha cliente, valor total, quantidade de parcelas e primeiro vencimento.')
      return
    }
    if (Number(valorTotal) <= 0) {
      setError('O valor total deve ser maior que zero.')
      return
    }

    try {
      await contaReceberService.criarParcelado({
        cliente_usuario_id: Number(clienteUsuarioId),
        campanha_evento_id: campanhaEventoId ? Number(campanhaEventoId) : null,
        data_emissao: new Date().toISOString().slice(0, 10),
        primeiro_vencimento: primeiroVencimento,
        quantidade_parcelas: Number(quantidadeParcelas),
        valor_total: Number(valorTotal),
        juros_valor: Number(jurosValor || 0),
        multa_valor: Number(multaValor || 0),
        desconto_valor: Number(descontoValor || 0),
        acrescimo_valor: Number(acrescimoValor || 0),
      })
      toast.success('Parcelas geradas com sucesso')
      setValorTotal('')
      setQuantidadeParcelas('1')
      setPrimeiroVencimento('')
      setClienteUsuarioId('')
      setCampanhaEventoId('')
      setJurosValor('')
      setMultaValor('')
      setDescontoValor('')
      setAcrescimoValor('')
      carregar()
    } catch (e) {
      setError(formatApiDetail(e.response?.data?.detail, 'Erro ao gerar parcelas'))
    }
  }

  const handleAbrirRecebimento = (conta) => {
    setContaSelecionada(conta)
    setValorRecebido(conta?.valor_aberto || '')
    setDataRecebimento(new Date().toISOString().slice(0, 10))
    setOpenRecebimento(true)
  }

  const handleSalvarRecebimento = async () => {
    if (!contaSelecionada || salvandoRecebimento) return
    const v = Number(valorRecebido)
    const aberto = Number(contaSelecionada.valor_aberto ?? 0)
    if (!dataRecebimento || Number.isNaN(v) || v <= 0) {
      toast.error('Informe data e um valor recebido maior que zero.')
      return
    }
    if (v > aberto + 0.0001) {
      toast.error(`O valor não pode ser maior que o saldo em aberto (${formatCurrency(aberto)}).`)
      return
    }
    setSalvandoRecebimento(true)
    try {
      await contaReceberService.registrarRecebimento(contaSelecionada.id, {
        data_recebimento: dataRecebimento,
        valor_recebido: v,
      })
      toast.success('Recebimento registrado')
      setOpenRecebimento(false)
      setContaSelecionada(null)
      carregar()
    } catch (e) {
      toast.error(formatApiDetail(e.response?.data?.detail, 'Erro ao registrar recebimento'))
    } finally {
      setSalvandoRecebimento(false)
    }
  }

  const handleAbrirRenegociacao = (grupoId) => {
    setGrupoRenegociacao(grupoId)
    setRenegociacaoPrimeiroVencimento(new Date().toISOString().slice(0, 10))
    setPreviewRenegociacao(null)
    setOpenRenegociacao(true)
  }

  const handleSimularRenegociacao = async () => {
    try {
      const preview = await contaReceberService.simularRenegociacaoGrupo(grupoRenegociacao, {
        novo_primeiro_vencimento: renegociacaoPrimeiroVencimento,
        quantidade_parcelas: Number(renegociacaoParcelas),
        juros_valor: Number(renegociacaoJuros || 0),
        multa_valor: Number(renegociacaoMulta || 0),
        desconto_valor: Number(renegociacaoDesconto || 0),
        acrescimo_valor: Number(renegociacaoAcrescimo || 0),
      })
      setPreviewRenegociacao(preview)
    } catch (e) {
      toast.error(formatApiDetail(e.response?.data?.detail, 'Erro ao simular renegociação'))
    }
  }

  const handleRenegociar = async () => {
    try {
      await contaReceberService.renegociarGrupo(grupoRenegociacao, {
        novo_primeiro_vencimento: renegociacaoPrimeiroVencimento,
        quantidade_parcelas: Number(renegociacaoParcelas),
        juros_valor: Number(renegociacaoJuros || 0),
        multa_valor: Number(renegociacaoMulta || 0),
        desconto_valor: Number(renegociacaoDesconto || 0),
        acrescimo_valor: Number(renegociacaoAcrescimo || 0),
      })
      toast.success('Grupo renegociado com sucesso')
      setOpenRenegociacao(false)
      carregar()
    } catch (e) {
      toast.error(formatApiDetail(e.response?.data?.detail, 'Erro ao renegociar grupo'))
    }
  }

  const nomeCliente = (clienteId) => usuarios.find((u) => u.id === clienteId)?.nome || '-'
  const nomeCampanha = (campanhaId) => campanhas.find((c) => c.id === campanhaId)?.nome || '-'

  return (
    <Box>
      <Typography variant="h4" sx={{ mb: 2 }}>
        Contas a Receber
      </Typography>
      <Paper sx={{ p: 2 }}>
        <Typography variant="h6" sx={{ mb: 2 }}>
          Gerar Parcelamento
        </Typography>
        {user?.empresa_id == null && (
          <Alert severity="warning" sx={{ mb: 2 }}>
            Acesse com um usuário vinculado a uma empresa (ou selecione a empresa no login) para criar e visualizar contas a receber apenas desse cadastro.
          </Alert>
        )}
        {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

        <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', mb: 2 }}>
          <TextField label="Filtro Documento" value={filtroDocumento} onChange={(e) => setFiltroDocumento(e.target.value)} />
          <Autocomplete
            options={OPCOES_SITUACAO_FILTRO}
            sx={{ minWidth: 280 }}
            getOptionLabel={(option) => option.label}
            isOptionEqualToValue={(option, value) => option.value === value.value}
            value={filtroSituacao}
            onChange={(_, value) => setFiltroSituacao(value)}
            renderInput={(params) => <TextField {...params} label="Filtro Situação" placeholder="Todas" />}
          />
          <TextField label="Filtro Grupo" value={filtroGrupo} onChange={(e) => setFiltroGrupo(e.target.value)} />
          <TextField
            label="Vencimento de"
            type="date"
            value={filtroInicio}
            onChange={(e) => setFiltroInicio(e.target.value)}
            InputLabelProps={{ shrink: true }}
          />
          <TextField
            label="Vencimento até"
            type="date"
            value={filtroFim}
            onChange={(e) => setFiltroFim(e.target.value)}
            InputLabelProps={{ shrink: true }}
          />
          <Autocomplete
            options={usuarios}
            sx={{ minWidth: 280 }}
            getOptionLabel={(option) => `${option.nome} (${option.email})`}
            isOptionEqualToValue={(option, value) => option.id === value.id}
            value={filtroCliente}
            onChange={(_, value) => setFiltroCliente(value)}
            renderInput={(params) => <TextField {...params} label="Filtro Cliente" />}
          />
          <Autocomplete
            options={campanhasNoFiltro}
            sx={{ minWidth: 280 }}
            getOptionLabel={(option) => option.nome}
            isOptionEqualToValue={(option, value) => option.id === value.id}
            value={filtroCampanha}
            onChange={(_, value) => setFiltroCampanha(value)}
            renderInput={(params) => <TextField {...params} label="Filtro Campanha" />}
          />
          <Button
            variant="outlined"
            onClick={() => {
              setFiltroDocumento('')
              setFiltroSituacao(null)
              setFiltroGrupo('')
              setFiltroCliente(null)
              setFiltroCampanha(null)
              setFiltroInicio('')
              setFiltroFim('')
            }}
          >
            Limpar Filtros
          </Button>
        </Box>

        <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', mb: 3 }}>
          <TextField label="Valor Total" type="number" value={valorTotal} onChange={(e) => setValorTotal(e.target.value)} inputProps={{ min: 0.01, step: 0.01 }} />
          <TextField label="Qtd. Parcelas" type="number" value={quantidadeParcelas} onChange={(e) => setQuantidadeParcelas(e.target.value)} inputProps={{ min: 1, max: 120 }} />
          <TextField
            label="Primeiro Vencimento"
            type="date"
            value={primeiroVencimento}
            onChange={(e) => setPrimeiroVencimento(e.target.value)}
            InputLabelProps={{ shrink: true }}
          />
          <Autocomplete
            options={usuarios}
            sx={{ minWidth: 280 }}
            getOptionLabel={(option) => `${option.nome} (${option.email})`}
            isOptionEqualToValue={(option, value) => option.id === value.id}
            value={usuarios.find((u) => String(u.id) === String(clienteUsuarioId)) || null}
            onChange={(_, value) => setClienteUsuarioId(value ? String(value.id) : '')}
            renderInput={(params) => <TextField {...params} label="Cliente/Usuário (obrigatório)" />}
          />
          <Autocomplete
            options={campanhasNoFormulario}
            sx={{ minWidth: 280 }}
            getOptionLabel={(option) => option.nome}
            isOptionEqualToValue={(option, value) => option.id === value.id}
            value={campanhasNoFormulario.find((c) => String(c.id) === String(campanhaEventoId)) || null}
            onChange={(_, value) => setCampanhaEventoId(value ? String(value.id) : '')}
            renderInput={(params) => (
              <TextField
                {...params}
                label="Campanha/Evento"
                helperText="Apenas campanhas da empresa do seu login"
              />
            )}
          />
          <TextField label="Juros" type="number" value={jurosValor} onChange={(e) => setJurosValor(e.target.value)} inputProps={{ min: 0, step: 0.01 }} />
          <TextField label="Multa" type="number" value={multaValor} onChange={(e) => setMultaValor(e.target.value)} inputProps={{ min: 0, step: 0.01 }} />
          <TextField label="Desconto" type="number" value={descontoValor} onChange={(e) => setDescontoValor(e.target.value)} inputProps={{ min: 0, step: 0.01 }} />
          <TextField label="Acréscimo" type="number" value={acrescimoValor} onChange={(e) => setAcrescimoValor(e.target.value)} inputProps={{ min: 0, step: 0.01 }} />
          <Button variant="contained" onClick={handleCriar}>Gerar</Button>
        </Box>

        <Typography variant="h6" sx={{ mb: 1 }}>Parcelas</Typography>
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Documento</TableCell>
                <TableCell>Cliente</TableCell>
                <TableCell>Campanha</TableCell>
                <TableCell>Grupo</TableCell>
                <TableCell>Parcela</TableCell>
                <TableCell>Vencimento</TableCell>
                <TableCell>Final</TableCell>
                <TableCell>Aberto</TableCell>
                <TableCell>Status Op.</TableCell>
                <TableCell>Situação</TableCell>
                <TableCell>Ações</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {!loading && contas.map((c) => (
                <TableRow key={c.id}>
                  <TableCell>{c.documento_numero}</TableCell>
                  <TableCell>{nomeCliente(c.cliente_usuario_id)}</TableCell>
                  <TableCell>{nomeCampanha(c.campanha_evento_id)}</TableCell>
                  <TableCell>{c.parcelamento_grupo_id}</TableCell>
                  <TableCell>{c.parcela_numero}/{c.total_parcelas}</TableCell>
                  <TableCell>{formatDate(c.data_vencimento)}</TableCell>
                  <TableCell>{formatCurrency(c.valor_final || 0)}</TableCell>
                  <TableCell>{formatCurrency(c.valor_aberto || 0)}</TableCell>
                  <TableCell>{c.status_operacional}</TableCell>
                  <TableCell>{c.situacao_financeira}</TableCell>
                  <TableCell>
                    <Box sx={{ display: 'flex', gap: 1 }}>
                      <Button
                        size="small"
                        variant="outlined"
                        disabled={Number(c.valor_aberto) <= 0 || c.status_operacional !== 'ativo'}
                        onClick={() => handleAbrirRecebimento(c)}
                      >
                        Receber
                      </Button>
                      <Button
                        size="small"
                        variant="outlined"
                        disabled={Number(c.valor_aberto) <= 0 || c.status_operacional !== 'ativo'}
                        onClick={() => handleAbrirRenegociacao(c.parcelamento_grupo_id)}
                      >
                        Renegociar Grupo
                      </Button>
                    </Box>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>

      <Dialog open={openRecebimento} onClose={() => setOpenRecebimento(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Registrar Recebimento</DialogTitle>
        <DialogContent sx={{ display: 'flex', gap: 2, flexDirection: 'column', pt: 2 }}>
          {contaSelecionada && (
            <Typography variant="body2" color="text.secondary">
              Saldo em aberto: {formatCurrency(Number(contaSelecionada.valor_aberto ?? 0))}
            </Typography>
          )}
          <TextField
            label="Data de Recebimento"
            type="date"
            value={dataRecebimento}
            onChange={(e) => setDataRecebimento(e.target.value)}
            InputLabelProps={{ shrink: true }}
          />
          <TextField
            label="Valor Recebido"
            type="number"
            value={valorRecebido}
            onChange={(e) => setValorRecebido(e.target.value)}
            inputProps={{ min: 0.01, step: 0.01 }}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenRecebimento(false)} disabled={salvandoRecebimento}>Cancelar</Button>
          <Button variant="contained" onClick={handleSalvarRecebimento} disabled={salvandoRecebimento}>
            {salvandoRecebimento ? 'Salvando…' : 'Salvar'}
          </Button>
        </DialogActions>
      </Dialog>

      <Dialog open={openRenegociacao} onClose={() => setOpenRenegociacao(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Renegociar Grupo</DialogTitle>
        <DialogContent sx={{ display: 'flex', gap: 2, flexDirection: 'column', pt: 2 }}>
          <TextField label="Grupo" value={grupoRenegociacao} disabled />
          <TextField
            label="Novo Primeiro Vencimento"
            type="date"
            value={renegociacaoPrimeiroVencimento}
            onChange={(e) => setRenegociacaoPrimeiroVencimento(e.target.value)}
            InputLabelProps={{ shrink: true }}
          />
          <TextField label="Quantidade de Parcelas" type="number" value={renegociacaoParcelas} onChange={(e) => setRenegociacaoParcelas(e.target.value)} />
          <TextField label="Juros" type="number" value={renegociacaoJuros} onChange={(e) => setRenegociacaoJuros(e.target.value)} />
          <TextField label="Multa" type="number" value={renegociacaoMulta} onChange={(e) => setRenegociacaoMulta(e.target.value)} />
          <TextField label="Desconto" type="number" value={renegociacaoDesconto} onChange={(e) => setRenegociacaoDesconto(e.target.value)} />
          <TextField label="Acréscimo" type="number" value={renegociacaoAcrescimo} onChange={(e) => setRenegociacaoAcrescimo(e.target.value)} />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenRenegociacao(false)}>Cancelar</Button>
          <Button variant="outlined" onClick={handleSimularRenegociacao}>Simular</Button>
          <Button variant="contained" onClick={handleRenegociar}>Renegociar</Button>
        </DialogActions>
        {previewRenegociacao && (
          <Box sx={{ p: 2 }}>
            <Typography variant="subtitle2" sx={{ mb: 1 }}>
              Saldo: {formatCurrency(previewRenegociacao.saldo_total)} | Total renegociado: {formatCurrency(previewRenegociacao.valor_final_total)}
            </Typography>
            {previewRenegociacao.parcelas?.map((p) => (
              <Typography key={p.parcela_numero} variant="body2">
                Parcela {p.parcela_numero}/{p.total_parcelas} - {formatDate(p.data_vencimento)} - {formatCurrency(p.valor_final)}
              </Typography>
            ))}
          </Box>
        )}
      </Dialog>
    </Box>
  )
}

export default ContasAReceber

