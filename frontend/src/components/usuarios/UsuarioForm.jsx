import React, { useState, useEffect } from 'react'
import { TextField, Button, Box, Grid, MenuItem, FormControl, InputLabel, Select } from '@mui/material'
import { usuarioService } from '../../services/usuarioService'
import classeService from '../../services/classeService'
import { toast } from 'react-toastify'

const UsuarioForm = ({ usuario, onSalvar, onCancelar, somenteCliente = false, empresaIdClasses = null }) => {
  const [formData, setFormData] = useState({
    nome: '',
    cpf: '',
    email: '',
    telefone: '',
    endereco: '',
    data_nascimento: '',
    senha: '',
    tipo_usuario: 'comum',
    classe_id: '',
  })
  const [loading, setLoading] = useState(false)
  const [classes, setClasses] = useState([])
  const [loadingClasses, setLoadingClasses] = useState(false)

  useEffect(() => {
    const carregarClasses = async () => {
      setLoadingClasses(true)
      try {
        const data = await classeService.listar(empresaIdClasses)
        setClasses(data)
      } catch (error) {
        toast.error('Erro ao carregar classes')
      } finally {
        setLoadingClasses(false)
      }
    }
    carregarClasses()
  }, [empresaIdClasses])

  useEffect(() => {
    if (usuario) {
      // Formatar data de nascimento para o formato do input type="date" (YYYY-MM-DD)
      let dataNascimentoFormatada = ''
      if (usuario.data_nascimento) {
        try {
          const data = new Date(usuario.data_nascimento)
          if (!isNaN(data.getTime())) {
            dataNascimentoFormatada = data.toISOString().split('T')[0]
          }
        } catch (error) {
          // Ignorar erro de parse e deixar em branco
        }
      }
      setFormData({
        nome: usuario.nome || '',
        cpf: usuario.cpf || '',
        email: usuario.email || '',
        telefone: usuario.telefone || '',
        endereco: usuario.endereco || '',
        data_nascimento: dataNascimentoFormatada,
        senha: '',
        tipo_usuario: usuario.tipo_usuario || 'comum',
        classe_id: usuario.classe_id || '',
      })
    } else {
      // Resetar formulário quando criar novo usuário
      setFormData({
        nome: '',
        cpf: '',
        email: '',
        telefone: '',
        endereco: '',
        data_nascimento: '',
        senha: '',
        tipo_usuario: 'comum',
        classe_id: '',
      })
    }
  }, [usuario])

  const handleChange = (field) => (e) => {
    setFormData({ ...formData, [field]: e.target.value })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)

    try {
      const dadosParaEnviar = { ...formData }
      // Converter classe_id vazio para null
      if (dadosParaEnviar.classe_id === '') {
        dadosParaEnviar.classe_id = null
      }
      // Converter data_nascimento vazia para null, mas sempre incluir o campo
      if (dadosParaEnviar.data_nascimento === '') {
        dadosParaEnviar.data_nascimento = null
      }
      // Garantir que data_nascimento sempre esteja presente (mesmo que null)
      // para que o backend saiba que o campo foi enviado
      if (!('data_nascimento' in dadosParaEnviar)) {
        dadosParaEnviar.data_nascimento = null
      }
      
      if (usuario) {
        // Remover campos que não devem ser enviados na atualização
        const dadosAtualizacao = {
          nome: dadosParaEnviar.nome,
          cpf: dadosParaEnviar.cpf,
          email: dadosParaEnviar.email,
          telefone: dadosParaEnviar.telefone,
          endereco: dadosParaEnviar.endereco,
          data_nascimento: dadosParaEnviar.data_nascimento,
          tipo_usuario: somenteCliente ? 'comum' : dadosParaEnviar.tipo_usuario,
          classe_id: dadosParaEnviar.classe_id,
        }
        
        await usuarioService.atualizar(usuario.id, dadosAtualizacao)
        toast.success(somenteCliente ? 'Cliente atualizado com sucesso' : 'Usuário atualizado com sucesso')
      } else {
        const criar = { ...dadosParaEnviar }
        if (somenteCliente) criar.tipo_usuario = 'comum'
        await usuarioService.criar(criar, somenteCliente ? empresaIdClasses : null)
        toast.success(somenteCliente ? 'Cliente cadastrado com sucesso' : 'Usuário criado com sucesso')
      }
      onSalvar()
    } catch (error) {
      let errorMessage = 'Erro ao salvar usuário'
      
      if (error.response?.data) {
        const errorData = error.response.data
        
        // FastAPI retorna detalhes de validação como array ou string
        if (Array.isArray(errorData.detail)) {
          // Erro de validação do Pydantic (422)
          errorMessage = errorData.detail.map((errItem) => {
            if (typeof errItem === 'object' && errItem.msg) {
              return `${errItem.loc?.join('.') || ''}: ${errItem.msg}`
            }
            return String(errItem)
          }).join(', ')
        } else if (errorData.detail) {
          // Erro simples (string)
          errorMessage = typeof errorData.detail === 'string' ? errorData.detail : JSON.stringify(errorData.detail)
        } else if (errorData.message) {
          errorMessage = errorData.message
        }
      }
      
      toast.error(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <Grid container spacing={2}>
        <Grid item xs={12}>
          <TextField
            fullWidth
            label="Nome"
            value={formData.nome}
            onChange={handleChange('nome')}
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="CPF"
            value={formData.cpf}
            onChange={handleChange('cpf')}
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Telefone"
            value={formData.telefone}
            onChange={handleChange('telefone')}
            required
          />
        </Grid>
        <Grid item xs={12}>
          <TextField
            fullWidth
            label="Email"
            type="email"
            value={formData.email}
            onChange={handleChange('email')}
            required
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
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            type="date"
            label="Data de Nascimento (Opcional)"
            value={formData.data_nascimento}
            onChange={handleChange('data_nascimento')}
            InputLabelProps={{ shrink: true }}
          />
        </Grid>
        {!somenteCliente && (
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              select
              label="Tipo de Usuário"
              value={formData.tipo_usuario}
              onChange={handleChange('tipo_usuario')}
              required
            >
              <MenuItem value="comum">Comum</MenuItem>
              <MenuItem value="admin">Admin</MenuItem>
            </TextField>
          </Grid>
        )}
        <Grid item xs={12} sm={6}>
          <FormControl fullWidth>
            <InputLabel>Classe</InputLabel>
            <Select
              value={
                formData.classe_id != null &&
                formData.classe_id !== '' &&
                classes.some((c) => String(c.id) === String(formData.classe_id))
                  ? formData.classe_id
                  : ''
              }
              onChange={handleChange('classe_id')}
              label="Classe"
              disabled={loadingClasses}
            >
              <MenuItem value="">Nenhuma</MenuItem>
              {classes.map((classe) => (
                <MenuItem key={classe.id} value={classe.id}>
                  {classe.nome}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </Grid>
        {!usuario && (
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Senha"
              type="password"
              value={formData.senha}
              onChange={handleChange('senha')}
              required
              helperText="Mínimo 8 caracteres"
            />
          </Grid>
        )}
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

export default UsuarioForm

