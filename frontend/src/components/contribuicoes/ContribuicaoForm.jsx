import React, { useState, useEffect } from 'react'
import { TextField, Button, Box, Grid, MenuItem, InputAdornment } from '@mui/material'
import { contribuicaoService } from '../../services/contribuicaoService'
import { categoriaService } from '../../services/categoriaService'
import { sindicatoService } from '../../services/sindicatoService'
import { usuarioService } from '../../services/usuarioService'
import { campanhaEventoService } from '../../services/campanhaEventoService'
import { toast } from 'react-toastify'
import { useSindicato } from '../../context/SindicatoContext'
import { useAuth } from '../../context/AuthContext'
import { formatCurrency } from '../../utils/formatters'

const ContribuicaoForm = ({
  onSalvar,
  onCancelar,
  allowSelectUser = false,
  contribuicao = null,
  modoEdicao = false,
  showVinculoContaReceber = true,
}) => {
  const { empresaIdSelecionada } = useSindicato()
  const { isMaster, user } = useAuth()
  const [formData, setFormData] = useState({
    categoria_id: contribuicao?.categoria_id?.toString() || '',
    valor: contribuicao?.valor?.toString() || '',
    data_pagamento: contribuicao?.data_pagamento || new Date().toISOString().split('T')[0],
    observacoes: contribuicao?.observacoes || '',
    comprovante: null,
    usuario_id: contribuicao?.usuario_id?.toString() || '',
    campanha_evento_id: contribuicao?.campanha_evento_id?.toString() || '',
  })
  const [categorias, setCategorias] = useState([])
  const [campanhas, setCampanhas] = useState([])
  const [usuarios, setUsuarios] = useState([])
  const [loading, setLoading] = useState(false)
  const [loadingData, setLoadingData] = useState(true)
  const [comprovanteObrigatorio, setComprovanteObrigatorio] = useState(true)
  const [contasVinculo, setContasVinculo] = useState([])
  const [loadingContasVinculo, setLoadingContasVinculo] = useState(false)
  const [contaReceberId, setContaReceberId] = useState('')

  useEffect(() => {
    const carregarDados = async () => {
      try {
        setLoadingData(true)
        
        // Carregar categorias, campanhas, valor sugerido e parâmetros do sindicato
        const empresaId = isMaster() && empresaIdSelecionada ? Number(empresaIdSelecionada) : null
        const [cats, campanhasList, valorSugerido, sindicatoData] = await Promise.all([
          categoriaService.listar(),
          campanhaEventoService.listarAtivas(empresaId),
          modoEdicao ? Promise.resolve(null) : sindicatoService.obterValorSugerido(),
          sindicatoService.obter(empresaId),
        ])
        
        // Configurar comprovante obrigatório
        setComprovanteObrigatorio(sindicatoData?.comprovante_obrigatorio !== false)
        
        setCategorias(cats || [])
        setCampanhas(campanhasList || [])
        
        // Selecionar campanha padrão automaticamente apenas se não for edição e não tiver campanha definida
        if (!modoEdicao && campanhasList && campanhasList.length > 0 && !formData.campanha_evento_id) {
          const campanhaPadrao = campanhasList.find(c => c.is_padrao) || campanhasList[0]
          const newFormData = {
            ...formData,
            campanha_evento_id: campanhaPadrao.id.toString(),
          }
          
          // Se a campanha padrão tem valor_padrao e não há valor definido, usar o valor padrão
          // Mas só se não houver valor_sugerido ou se valor_sugerido for menor prioridade
          if (campanhaPadrao.valor_padrao && !formData.valor) {
            newFormData.valor = campanhaPadrao.valor_padrao.toString()
          }
          
          setFormData(newFormData)
        }
        
        // Carregar usuários apenas se allowSelectUser for true
        if (allowSelectUser) {
          try {
            // Limite máximo do backend é 100, vamos carregar 100 usuários ativos
            const usuariosList = await usuarioService.listar(0, 100)
            if (Array.isArray(usuariosList)) {
              // Filtrar apenas usuários ativos
              setUsuarios(usuariosList.filter(u => u && u.ativo !== false))
            } else {
              setUsuarios([])
            }
          } catch (userError) {
            console.error('Erro ao carregar usuários:', userError)
            const errorMessage = userError.response?.data?.detail || 'Erro ao carregar lista de usuários'
            toast.error(errorMessage)
            setUsuarios([])
          }
        }
        
        // Se não houver valor_padrao da campanha, usar valor_sugerido do sindicato
        if (!modoEdicao && valorSugerido?.valor_sugerido && !formData.valor) {
          // Verificar se a campanha selecionada tem valor_padrao
          const campanhaSelecionadaId = formData.campanha_evento_id || (campanhasList?.find(c => c.is_padrao)?.id.toString())
          const campanhaSelecionada = campanhasList?.find(c => c.id.toString() === campanhaSelecionadaId)
          
          // Só usar valor_sugerido se a campanha não tiver valor_padrao
          if (!campanhaSelecionada?.valor_padrao) {
            setFormData((prev) => ({
              ...prev,
              valor: valorSugerido.valor_sugerido.toString(),
            }))
          }
        }
      } catch (error) {
        console.error('Erro ao carregar dados:', error)
        const errorMessage = error.response?.data?.detail || error.message || 'Erro ao carregar dados'
        console.error('Detalhes do erro:', {
          message: error.message,
          response: error.response?.data,
          status: error.response?.status,
        })
        toast.error(errorMessage)
      } finally {
        setLoadingData(false)
      }
    }
    carregarDados()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [allowSelectUser, modoEdicao])

  useEffect(() => {
    if (modoEdicao || !showVinculoContaReceber) {
      setContasVinculo([])
      return
    }
    const campanhaId = formData.campanha_evento_id
    if (!campanhaId) {
      setContasVinculo([])
      setContaReceberId('')
      return
    }
    if (allowSelectUser && !formData.usuario_id) {
      setContasVinculo([])
      setContaReceberId('')
      return
    }
    let cancelled = false
    const carregar = async () => {
      setLoadingContasVinculo(true)
      try {
        const usuarioParam = allowSelectUser ? formData.usuario_id : null
        const data = await contribuicaoService.listarContasReceberParaVinculo({
          campanha_evento_id: Number(campanhaId),
          usuario_id: usuarioParam,
        })
        if (!cancelled) setContasVinculo(Array.isArray(data) ? data : [])
      } catch (err) {
        if (!cancelled) {
          console.error(err)
          setContasVinculo([])
        }
      } finally {
        if (!cancelled) setLoadingContasVinculo(false)
      }
    }
    carregar()
    return () => {
      cancelled = true
    }
  }, [
    modoEdicao,
    showVinculoContaReceber,
    formData.campanha_evento_id,
    formData.usuario_id,
    allowSelectUser,
  ])

  useEffect(() => {
    setContaReceberId('')
  }, [formData.campanha_evento_id, allowSelectUser, formData.usuario_id, user?.id])

  useEffect(() => {
    if (!contaReceberId) return
    const ok = contasVinculo.some((c) => String(c.id) === String(contaReceberId))
    if (!ok) setContaReceberId('')
  }, [contasVinculo, contaReceberId])

  const handleChange = (field) => (e) => {
    if (field === 'comprovante') {
      setFormData({ ...formData, comprovante: e.target.files[0] })
    } else if (field === 'campanha_evento_id' && !modoEdicao) {
      // Quando a campanha é alterada, usar o valor_padrao se disponível
      const campanhaId = e.target.value
      const campanhaSelecionada = campanhas.find(c => c.id.toString() === campanhaId)
      
      const newFormData = { ...formData, [field]: campanhaId }
      
      // Se a campanha tem valor_padrao e o campo valor está vazio, preencher com o valor padrão
      if (campanhaSelecionada?.valor_padrao && !formData.valor) {
        newFormData.valor = campanhaSelecionada.valor_padrao.toString()
      } else if (campanhaSelecionada?.valor_padrao) {
        // Se já tem valor, oferecer o valor padrão como sugestão (pode ser sobrescrito)
        // Mas vamos sempre atualizar para o valor padrão quando a campanha muda
        newFormData.valor = campanhaSelecionada.valor_padrao.toString()
      }
      
      setFormData(newFormData)
    } else {
      setFormData({ ...formData, [field]: e.target.value })
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    // Validar usuário (obrigatório quando allowSelectUser está ativo)
    if (allowSelectUser && !formData.usuario_id) {
      toast.error('Selecione um usuário')
      return
    }
    
    // Validar comprovante apenas na criação e se for obrigatório
    if (!modoEdicao && comprovanteObrigatorio && !formData.comprovante) {
      toast.error('Comprovante é obrigatório')
      return
    }
    
    setLoading(true)

    try {
      if (modoEdicao && contribuicao) {
        // Modo edição: apenas categoria e campanha podem ser alteradas
        const updateData = {}
        if (formData.categoria_id && formData.categoria_id !== contribuicao.categoria_id?.toString()) {
          updateData.categoria_id = parseInt(formData.categoria_id)
        }
        // Sempre incluir campanha_evento_id se foi alterado (incluindo mudança para vazio/null)
        const campanhaIdAtual = contribuicao.campanha_evento_id?.toString() || ''
        const campanhaIdNovo = formData.campanha_evento_id || null
        if (campanhaIdAtual !== (campanhaIdNovo || '')) {
          updateData.campanha_evento_id = campanhaIdNovo ? parseInt(campanhaIdNovo) : null
        }
        
        if (Object.keys(updateData).length === 0) {
          toast.info('Nenhuma alteração detectada')
          setLoading(false)
          return
        }
        
        await contribuicaoService.atualizar(contribuicao.id, updateData)
        toast.success('Contribuição atualizada com sucesso')
      } else {
        // Modo criação
        const formDataToSend = new FormData()
        formDataToSend.append('categoria_id', formData.categoria_id)
        formDataToSend.append('valor', formData.valor)
        formDataToSend.append('data_pagamento', formData.data_pagamento)
        if (formData.observacoes) {
          formDataToSend.append('observacoes', formData.observacoes)
        }
        if (formData.campanha_evento_id) {
          formDataToSend.append('campanha_evento_id', formData.campanha_evento_id)
        }
        if (contaReceberId) {
          formDataToSend.append('conta_receber_id', contaReceberId)
        }
        if (allowSelectUser && formData.usuario_id) {
          formDataToSend.append('usuario_id', formData.usuario_id)
        }
        // Enviar comprovante apenas se foi fornecido
        if (formData.comprovante) {
          formDataToSend.append('comprovante', formData.comprovante)
        }

        await contribuicaoService.criar(formDataToSend)
        toast.success('Contribuição criada com sucesso')
      }
      onSalvar()
    } catch (error) {
      toast.error(error.response?.data?.detail || (modoEdicao ? 'Erro ao atualizar contribuição' : 'Erro ao criar contribuição'))
    } finally {
      setLoading(false)
    }
  }

  if (loadingData) {
    return <div>Carregando...</div>
  }

  return (
    <form onSubmit={handleSubmit}>
      <Grid container spacing={2}>
        {allowSelectUser && (
          <Grid item xs={12}>
            <TextField
              fullWidth
              select
              label="Usuário"
              value={formData.usuario_id}
              onChange={handleChange('usuario_id')}
              required
              disabled={modoEdicao}
            >
              {usuarios.map((user) => (
                <MenuItem key={user.id} value={user.id}>
                  {user.nome} ({user.email})
                </MenuItem>
              ))}
            </TextField>
          </Grid>
        )}
        <Grid item xs={12}>
          <TextField
            fullWidth
            select
            label="Categoria"
            value={formData.categoria_id}
            onChange={handleChange('categoria_id')}
            required
          >
            {categorias.map((cat) => (
              <MenuItem key={cat.id} value={cat.id.toString()}>
                {cat.nome}
              </MenuItem>
            ))}
          </TextField>
        </Grid>
        <Grid item xs={12}>
          <TextField
            fullWidth
            select
            label="Campanha/Evento"
            value={formData.campanha_evento_id}
            onChange={handleChange('campanha_evento_id')}
            required
          >
            {campanhas.map((campanha) => (
              <MenuItem key={campanha.id} value={campanha.id.toString()}>
                {campanha.nome} {campanha.is_padrao ? '(Padrão)' : ''}
              </MenuItem>
            ))}
          </TextField>
        </Grid>
        {!modoEdicao && showVinculoContaReceber && (
          <Grid item xs={12}>
            <TextField
              fullWidth
              select
              label="Vincular a conta a receber (opcional)"
              value={
                contaReceberId &&
                contasVinculo.some((c) => String(c.id) === String(contaReceberId))
                  ? contaReceberId
                  : ''
              }
              onChange={(e) => setContaReceberId(e.target.value)}
              disabled={!formData.campanha_evento_id || loadingContasVinculo || (allowSelectUser && !formData.usuario_id)}
              helperText={
                allowSelectUser && !formData.usuario_id
                  ? 'Selecione o usuário para listar as parcelas.'
                  : 'Mesmo cliente e mesma campanha; valor da contribuição não pode exceder o saldo em aberto da parcela.'
              }
            >
              <MenuItem value="">
                <em>Nenhum — apenas contribuição (fluxo atual)</em>
              </MenuItem>
              {contasVinculo.map((c) => (
                <MenuItem key={c.id} value={String(c.id)}>
                  {c.documento_numero} · Parc. {c.parcela_numero}/{c.total_parcelas} · Venc.{' '}
                  {c.data_vencimento} · Aberto {formatCurrency(c.valor_aberto)}
                </MenuItem>
              ))}
            </TextField>
          </Grid>
        )}
        {!modoEdicao && (
          <>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Valor"
                type="number"
                value={formData.valor}
                onChange={handleChange('valor')}
                required
                InputProps={{
                  startAdornment: <InputAdornment position="start">R$</InputAdornment>,
                }}
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Data do Pagamento"
                type="date"
                value={formData.data_pagamento}
                onChange={handleChange('data_pagamento')}
                required
                InputLabelProps={{ shrink: true }}
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label={`Comprovante (PDF ou JPG, máx 1MB)${comprovanteObrigatorio ? '' : ' (Opcional)'}`}
                type="file"
                onChange={handleChange('comprovante')}
                inputProps={{ accept: '.pdf,.jpg,.jpeg' }}
                helperText={comprovanteObrigatorio ? 'Comprovante obrigatório para novas contribuições' : 'Comprovante opcional - você pode anexar posteriormente'}
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Observações"
                multiline
                rows={3}
                value={formData.observacoes}
                onChange={handleChange('observacoes')}
              />
            </Grid>
          </>
        )}
        {modoEdicao && (
          <Grid item xs={12}>
            <Box sx={{ p: 2, bgcolor: 'info.light', borderRadius: 1 }}>
              <strong>Modo Edição:</strong> Apenas categoria e campanha/evento podem ser alteradas.
            </Box>
          </Grid>
        )}
        <Grid item xs={12}>
          <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end' }}>
            <Button onClick={onCancelar}>Cancelar</Button>
            <Button type="submit" variant="contained" disabled={loading}>
              {loading ? (modoEdicao ? 'Atualizando...' : 'Salvando...') : (modoEdicao ? 'Atualizar' : 'Salvar')}
            </Button>
          </Box>
        </Grid>
      </Grid>
    </form>
  )
}

export default ContribuicaoForm
