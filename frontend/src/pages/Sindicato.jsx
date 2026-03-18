import React, { useState, useEffect } from 'react'
import {
  Container,
  Paper,
  TextField,
  Button,
  Typography,
  Box,
  Grid,
  InputAdornment,
} from '@mui/material'
import { sindicatoService } from '../services/sindicatoService'
import { Loading } from '../components/common/Loading'
import { toast } from 'react-toastify'
import { useSindicato } from '../context/SindicatoContext'
import { useAuth } from '../context/AuthContext'

const Sindicato = () => {
  const { nomeMenuSindicato, empresaIdSelecionada } = useSindicato()
  const { isMaster } = useAuth()
  const [loading, setLoading] = useState(true)
  const [editando, setEditando] = useState(false)
  const [formData, setFormData] = useState({
    razao_social: '',
    nome_fantasia: '',
    cnpj: '',
    endereco: '',
    email: '',
    telefone: '',
  })

  const carregarDados = async () => {
    setLoading(true)
    try {
      // Se for master, carregar empresa selecionada
      const empresaId = isMaster() ? empresaIdSelecionada : null
      const data = await sindicatoService.obter(empresaId)
      setFormData(data)
      setEditando(false) // Se não existir dados, já pode editar para criar
    } catch (error) {
      if (error.response?.status === 404) {
        // Dados não existem - permitir criação
        toast.info('Dados do sindicato não cadastrados. Preencha os campos e clique em Salvar para criar.')
        setEditando(true) // Já habilita edição para criar dados
      } else {
        toast.error('Erro ao carregar dados do sindicato')
      }
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    carregarDados()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [empresaIdSelecionada])

  const handleSalvar = async () => {
    try {
      // Se for master, enviar empresa_id selecionada
      const empresaId = isMaster() ? empresaIdSelecionada : null
      const data = await sindicatoService.atualizar(formData, empresaId)
      toast.success('Dados salvos com sucesso')
      setEditando(false)
      carregarDados()
    } catch (error) {
      const errorMsg = error.response?.data?.detail || 'Erro ao salvar dados'
      toast.error(errorMsg)
      console.error('Erro ao salvar sindicato:', error)
    }
  }

  const handleChange = (field) => (e) => {
    const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value
    setFormData({ ...formData, [field]: value })
  }

  if (loading) {
    return <Loading />
  }

  return (
    <Container maxWidth="md">
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
        <Typography variant="h4">
          Dados {nomeMenuSindicato !== 'Sindicato' ? `do ${nomeMenuSindicato}` : 'do Sindicato'}
        </Typography>
        {!editando && (
          <Button variant="contained" onClick={() => setEditando(true)}>
            Editar {nomeMenuSindicato !== 'Sindicato' ? nomeMenuSindicato : 'Dados'}
          </Button>
        )}
      </Box>

      <Paper sx={{ p: 3 }}>
        <Grid container spacing={2}>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Razão Social"
              value={formData.razao_social}
              onChange={handleChange('razao_social')}
              disabled={!editando}
            />
          </Grid>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Nome Fantasia"
              value={formData.nome_fantasia}
              onChange={handleChange('nome_fantasia')}
              disabled={!editando}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="CNPJ"
              value={formData.cnpj}
              onChange={handleChange('cnpj')}
              disabled={!editando}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="Telefone"
              value={formData.telefone}
              onChange={handleChange('telefone')}
              disabled={!editando}
            />
          </Grid>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Email"
              type="email"
              value={formData.email}
              onChange={handleChange('email')}
              disabled={!editando}
            />
          </Grid>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Endereço"
              multiline
              rows={3}
              value={formData.endereco}
              onChange={handleChange('endereco')}
              disabled={!editando}
            />
          </Grid>
          {editando && (
            <Grid item xs={12}>
              <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end' }}>
                <Button onClick={() => setEditando(false)}>Cancelar</Button>
                <Button variant="contained" onClick={handleSalvar}>
                  Salvar
                </Button>
              </Box>
            </Grid>
          )}
        </Grid>
      </Paper>
    </Container>
  )
}

export default Sindicato

