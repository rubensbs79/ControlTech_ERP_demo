import React, { useState, useEffect } from 'react'
import { TextField, Button, Box, Grid, MenuItem, InputAdornment } from '@mui/material'
import { despesaService } from '../../services/despesaService'
import { tipoDespesaService } from '../../services/tipoDespesaService'
import { campanhaEventoService } from '../../services/campanhaEventoService'
import { toast } from 'react-toastify'
import { useSindicato } from '../../context/SindicatoContext'
import { useAuth } from '../../context/AuthContext'

const DespesaForm = ({ despesa, onSalvar, onCancelar }) => {
  const { empresaIdSelecionada } = useSindicato()
  const { isMaster } = useAuth()
  const [formData, setFormData] = useState({
    tipo_id: '',
    valor: '',
    data_pagamento: new Date().toISOString().split('T')[0],
    descricao: '',
    campanha_evento_id: '',
    comprovante: null,
  })
  const [tipos, setTipos] = useState([])
  const [campanhas, setCampanhas] = useState([])
  const [loading, setLoading] = useState(false)
  const [loadingData, setLoadingData] = useState(true)

  useEffect(() => {
    const carregarDados = async () => {
      try {
        // Determinar empresa_id para filtrar campanhas
        // Se for master, sempre usar empresa selecionada para evitar duplicatas
        // Se não for master, o backend já filtra pela empresa do usuário
        let empresaIdParaFiltrar = null
        if (isMaster() && empresaIdSelecionada) {
          empresaIdParaFiltrar = empresaIdSelecionada
        }
        
        const [tiposData, campanhasData] = await Promise.all([
          tipoDespesaService.listar(),
          campanhaEventoService.listarAtivas(empresaIdParaFiltrar)
        ])
        setTipos(tiposData)
        setCampanhas(campanhasData)
        
        // Selecionar campanha padrão se existir (da empresa filtrada)
        const campanhaPadrao = campanhasData.find(c => c.is_padrao)
        
        if (despesa) {
          setFormData({
            tipo_id: despesa.tipo_id || '',
            valor: despesa.valor || '',
            data_pagamento: despesa.data_pagamento || new Date().toISOString().split('T')[0],
            descricao: despesa.descricao || '',
            campanha_evento_id: despesa.campanha_evento?.id?.toString() || (campanhaPadrao ? campanhaPadrao.id.toString() : ''),
            comprovante: null,
          })
        } else if (campanhaPadrao) {
          setFormData(prev => ({
            ...prev,
            campanha_evento_id: campanhaPadrao.id.toString()
          }))
        }
      } catch (error) {
        toast.error('Erro ao carregar dados')
      } finally {
        setLoadingData(false)
      }
    }
    carregarDados()
  }, [despesa, empresaIdSelecionada, isMaster])

  const handleChange = (field) => (e) => {
    if (field === 'comprovante') {
      setFormData({ ...formData, comprovante: e.target.files[0] })
    } else {
      setFormData({ ...formData, [field]: e.target.value })
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)

    try {
      if (despesa) {
        // Atualizar - sempre usar FormData para permitir envio de arquivo opcional
        const formDataToSend = new FormData()
        formDataToSend.append('tipo_id', formData.tipo_id)
        formDataToSend.append('valor', formData.valor)
        formDataToSend.append('data_pagamento', formData.data_pagamento)
        if (formData.descricao) {
          formDataToSend.append('descricao', formData.descricao)
        }
        if (formData.campanha_evento_id && formData.campanha_evento_id !== '') {
          formDataToSend.append('campanha_evento_id', formData.campanha_evento_id)
        }
        // Incluir comprovante apenas se um novo arquivo foi selecionado
        if (formData.comprovante) {
          formDataToSend.append('comprovante', formData.comprovante)
        }
        
        await despesaService.atualizar(despesa.id, formDataToSend)
        toast.success('Despesa atualizada com sucesso')
      } else {
        // Criar
        const formDataToSend = new FormData()
        formDataToSend.append('tipo_id', formData.tipo_id)
        formDataToSend.append('valor', formData.valor)
        formDataToSend.append('data_pagamento', formData.data_pagamento)
        if (formData.descricao) {
          formDataToSend.append('descricao', formData.descricao)
        }
        // Sempre enviar campanha_evento_id se tiver valor (mesmo que seja string vazia, o backend tratará)
        if (formData.campanha_evento_id && formData.campanha_evento_id !== '') {
          formDataToSend.append('campanha_evento_id', formData.campanha_evento_id)
        }
        if (formData.comprovante) {
          formDataToSend.append('comprovante', formData.comprovante)
        }

        await despesaService.criar(formDataToSend)
        toast.success('Despesa criada com sucesso')
      }
      onSalvar()
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao salvar despesa')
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
        <Grid item xs={12}>
          <TextField
            fullWidth
            select
            label="Tipo de Despesa"
            value={formData.tipo_id}
            onChange={handleChange('tipo_id')}
            required
          >
            {tipos.map((tipo) => (
              <MenuItem key={tipo.id} value={tipo.id}>
                {tipo.nome}
              </MenuItem>
            ))}
          </TextField>
        </Grid>
        <Grid item xs={12}>
          <TextField
            fullWidth
            label="Valor"
            type="number"
            value={formData.valor}
            onChange={handleChange('valor')}
            required
            step="0.01"
            min="0"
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
            label="Descrição"
            multiline
            rows={3}
            value={formData.descricao}
            onChange={handleChange('descricao')}
          />
        </Grid>
        <Grid item xs={12}>
          <TextField
            fullWidth
            select
            label="Campanha/Evento"
            value={formData.campanha_evento_id}
            onChange={handleChange('campanha_evento_id')}
          >
            {campanhas.map((campanha) => (
              <MenuItem key={campanha.id} value={campanha.id.toString()}>
                {campanha.nome} {campanha.is_padrao ? '(Padrão)' : ''}
              </MenuItem>
            ))}
          </TextField>
        </Grid>
        <Grid item xs={12}>
          <TextField
            fullWidth
            label={despesa ? "Alterar Comprovante (PDF ou JPG, máx 1MB)" : "Comprovante (PDF ou JPG, máx 1MB)"}
            type="file"
            onChange={handleChange('comprovante')}
            inputProps={{ accept: '.pdf,.jpg,.jpeg' }}
            helperText={despesa && despesa.comprovante_path ? "Deixe vazio para manter o comprovante atual" : ""}
          />
        </Grid>
        <Grid item xs={12}>
          <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end' }}>
            <Button onClick={onCancelar}>Cancelar</Button>
            <Button type="submit" variant="contained" disabled={loading}>
              {loading ? 'Salvando...' : 'Salvar'}
            </Button>
          </Box>
        </Grid>
      </Grid>
    </form>
  )
}

export default DespesaForm






