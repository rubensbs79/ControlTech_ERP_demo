import React, { useState, useEffect } from 'react'
import {
  Container,
  Paper,
  TextField,
  Button,
  Typography,
  Box,
  Grid,
  Divider,
} from '@mui/material'
import { useAuth } from '../context/AuthContext'
import { usuarioService } from '../services/usuarioService'
import { Loading } from '../components/common/Loading'
import { formatCPF, formatPhone } from '../utils/formatters'
import { toast } from 'react-toastify'

const Perfil = () => {
  const { user, updateUser } = useAuth()
  const [loading, setLoading] = useState(true)
  const [editando, setEditando] = useState(false)
  const [alterandoSenha, setAlterandoSenha] = useState(false)
  const [formData, setFormData] = useState({
    nome: '',
    cpf: '',
    email: '',
    telefone: '',
    endereco: '',
  })
  const [senhaData, setSenhaData] = useState({
    senha_atual: '',
    senha_nova: '',
    senha_nova_confirmacao: '',
  })

  useEffect(() => {
    if (user) {
      setFormData({
        nome: user.nome || '',
        cpf: user.cpf || '',
        email: user.email || '',
        telefone: user.telefone || '',
        endereco: user.endereco || '',
      })
      setLoading(false)
    }
  }, [user])

  const handleSalvar = async () => {
    try {
      const data = await usuarioService.atualizarPerfil(formData)
      updateUser(data)
      toast.success('Perfil atualizado com sucesso')
      setEditando(false)
    } catch (error) {
      toast.error('Erro ao atualizar perfil')
    }
  }

  const handleAlterarSenha = async () => {
    if (senhaData.senha_nova !== senhaData.senha_nova_confirmacao) {
      toast.error('As senhas não coincidem')
      return
    }

    try {
      await usuarioService.alterarSenha(senhaData.senha_atual, senhaData.senha_nova)
      toast.success('Senha alterada com sucesso')
      setAlterandoSenha(false)
      setSenhaData({
        senha_atual: '',
        senha_nova: '',
        senha_nova_confirmacao: '',
      })
    } catch (error) {
      toast.error('Erro ao alterar senha')
    }
  }

  const handleChange = (field) => (e) => {
    setFormData({ ...formData, [field]: e.target.value })
  }

  if (loading) {
    return <Loading />
  }

  return (
    <Container maxWidth="md">
      <Typography variant="h4" gutterBottom>
        Meu Perfil
      </Typography>

      <Paper sx={{ p: 3, mb: 3 }}>
        <Grid container spacing={2}>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Nome"
              value={formData.nome}
              onChange={handleChange('nome')}
              disabled={!editando}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="CPF"
              value={formData.cpf}
              onChange={handleChange('cpf')}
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
          {!editando && (
            <Grid item xs={12}>
              <Button variant="outlined" onClick={() => setEditando(true)}>
                Editar
              </Button>
            </Grid>
          )}
        </Grid>
      </Paper>

      <Paper sx={{ p: 3 }}>
        <Typography variant="h6" gutterBottom>
          Alterar Senha
        </Typography>
        <Divider sx={{ mb: 2 }} />
        <Grid container spacing={2}>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Senha Atual"
              type="password"
              value={senhaData.senha_atual}
              onChange={(e) => setSenhaData({ ...senhaData, senha_atual: e.target.value })}
              disabled={!alterandoSenha}
            />
          </Grid>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Nova Senha"
              type="password"
              value={senhaData.senha_nova}
              onChange={(e) => setSenhaData({ ...senhaData, senha_nova: e.target.value })}
              disabled={!alterandoSenha}
            />
          </Grid>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Confirmar Nova Senha"
              type="password"
              value={senhaData.senha_nova_confirmacao}
              onChange={(e) => setSenhaData({ ...senhaData, senha_nova_confirmacao: e.target.value })}
              disabled={!alterandoSenha}
            />
          </Grid>
          {alterandoSenha && (
            <Grid item xs={12}>
              <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end' }}>
                <Button onClick={() => setAlterandoSenha(false)}>Cancelar</Button>
                <Button variant="contained" onClick={handleAlterarSenha}>
                  Alterar Senha
                </Button>
              </Box>
            </Grid>
          )}
          {!alterandoSenha && (
            <Grid item xs={12}>
              <Button variant="outlined" onClick={() => setAlterandoSenha(true)}>
                Alterar Senha
              </Button>
            </Grid>
          )}
        </Grid>
      </Paper>
    </Container>
  )
}

export default Perfil






