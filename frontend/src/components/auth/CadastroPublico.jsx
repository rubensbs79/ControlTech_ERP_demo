import React, { useState, useEffect } from 'react'
import {
  TextField,
  Button,
  Box,
  Alert,
  Typography,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material'
import { authService } from '../../services/authService'
import classeService from '../../services/classeService'
import { sindicatoService } from '../../services/sindicatoService'
import { toast } from 'react-toastify'
import { API_URL } from '../../utils/constants'

const CadastroPublico = ({ onClose, empresaIdPreSelecionada, emailPrePreenchido }) => {
  const [empresaSelecionada, setEmpresaSelecionada] = useState(empresaIdPreSelecionada || '')
  const [empresas, setEmpresas] = useState([])
  const [loadingEmpresas, setLoadingEmpresas] = useState(false)
  const [empresaData, setEmpresaData] = useState(null)
  const [formData, setFormData] = useState({
    nome: '',
    cpf: '',
    email: emailPrePreenchido || '',
    telefone: '',
    endereco: '',
    data_nascimento: '',
    senha: '',
    confirmarSenha: '',
    empresa_id: empresaIdPreSelecionada || '',
    classe_id: '',
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [classes, setClasses] = useState([])
  const [loadingClasses, setLoadingClasses] = useState(false)
  
  // Se empresa_id vier da URL, não permitir alteração
  const empresaFixa = !!empresaIdPreSelecionada

  useEffect(() => {
    const carregarEmpresas = async () => {
      // Se empresa_id vier da URL, não carregar lista de empresas
      if (empresaFixa) {
        // Carregar dados da empresa específica
        try {
          const data = await sindicatoService.obter(parseInt(empresaIdPreSelecionada))
          setEmpresaData(data)
        } catch (error) {
          console.error('Erro ao carregar dados da empresa:', error)
          setError('Erro ao carregar dados da empresa')
        }
        return
      }
      
      setLoadingEmpresas(true)
      try {
        const data = await sindicatoService.listarPublico()
        setEmpresas(data)
      } catch (error) {
        console.error('Erro ao carregar empresas:', error)
        setError('Erro ao carregar lista de empresas')
      } finally {
        setLoadingEmpresas(false)
      }
    }
    carregarEmpresas()
  }, [empresaIdPreSelecionada, empresaFixa])

  useEffect(() => {
    const carregarClasses = async () => {
      if (!empresaSelecionada) {
        setClasses([])
        return
      }
      
      setLoadingClasses(true)
      try {
        // Listar classes públicas filtradas por empresa
        const data = await classeService.listar(parseInt(empresaSelecionada))
        setClasses(data)
      } catch (error) {
        console.error('Erro ao carregar classes:', error)
        setClasses([])
      } finally {
        setLoadingClasses(false)
      }
    }
    carregarClasses()
  }, [empresaSelecionada])

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    })
  }

  const handleEmpresaChange = (e) => {
    const empresaId = e.target.value
    setEmpresaSelecionada(empresaId)
    setFormData({
      ...formData,
      empresa_id: empresaId,
      classe_id: '', // Reset classe quando mudar empresa
    })
  }

  const formatCPF = (value) => {
    const numbers = value.replace(/\D/g, '')
    if (numbers.length <= 11) {
      return numbers.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4')
    }
    return value
  }

  const formatPhone = (value) => {
    const numbers = value.replace(/\D/g, '')
    if (numbers.length <= 11) {
      if (numbers.length === 11) {
        return numbers.replace(/(\d{2})(\d{5})(\d{4})/, '($1) $2-$3')
      }
      return numbers.replace(/(\d{2})(\d{4})(\d{4})/, '($1) $2-$3')
    }
    return value
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    // Validações
    if (!formData.empresa_id) {
      setError('Por favor, selecione uma empresa')
      return
    }

    if (!formData.data_nascimento || formData.data_nascimento.trim() === '') {
      setError('Data de nascimento é obrigatória')
      return
    }

    if (formData.senha !== formData.confirmarSenha) {
      setError('As senhas não coincidem')
      return
    }

    if (formData.senha.length < 8) {
      setError('A senha deve ter no mínimo 8 caracteres')
      return
    }

    setLoading(true)

    try {
      // Preparar dados para envio
      const dados = {
        nome: formData.nome,
        cpf: formData.cpf.replace(/\D/g, ''),
        email: formData.email,
        telefone: formData.telefone.replace(/\D/g, ''),
        endereco: formData.endereco,
        senha: formData.senha,
        empresa_id: parseInt(formData.empresa_id),
        classe_id: formData.classe_id || null,
      }
      
      // data_nascimento é obrigatório
      dados.data_nascimento = formData.data_nascimento

      await authService.cadastroPublico(dados)
      toast.success('Cadastro realizado com sucesso! Aguarde aprovação do administrador.')
      onClose()
      setEmpresaSelecionada('')
      setFormData({
        nome: '',
        cpf: '',
        email: '',
        telefone: '',
        endereco: '',
        data_nascimento: '',
        senha: '',
        confirmarSenha: '',
        empresa_id: '',
        classe_id: '',
      })
    } catch (err) {
      let errorMessage = 'Erro ao realizar cadastro'
      
      if (err.response?.data) {
        const errorData = err.response.data
        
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
          errorMessage = errorData.detail
        } else if (errorData.message) {
          errorMessage = errorData.message
        }
      } else if (err.message) {
        errorMessage = String(err.message)
      }
      
      // Garantir que errorMessage seja sempre uma string
      const errorString = typeof errorMessage === 'string' ? errorMessage : String(errorMessage)
      setError(errorString)
      toast.error(errorString)
    } finally {
      setLoading(false)
    }
  }

  // Se não tiver empresa selecionada, mostrar seletor de empresa
  if (!empresaSelecionada) {
    return (
      <Box sx={{ pt: 2 }}>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
          Primeiro, selecione a empresa para a qual deseja solicitar acesso.
        </Typography>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {typeof error === 'string' ? error : JSON.stringify(error)}
          </Alert>
        )}

        <FormControl fullWidth margin="normal">
          <InputLabel>Empresa *</InputLabel>
          <Select
            value={empresaSelecionada}
            onChange={handleEmpresaChange}
            label="Empresa *"
            disabled={loadingEmpresas}
            required
          >
            <MenuItem value="">Selecione uma empresa</MenuItem>
            {empresas.map((empresa) => (
              <MenuItem key={empresa.id} value={empresa.id.toString()}>
                {empresa.nome_fantasia || empresa.razao_social}
              </MenuItem>
            ))}
          </Select>
        </FormControl>

        <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2, mt: 3 }}>
          <Button onClick={onClose}>
            Cancelar
          </Button>
        </Box>
      </Box>
    )
  }

  return (
    <Box component="form" onSubmit={handleSubmit} sx={{ pt: 2 }}>
      {/* Logomarca da empresa (se disponível) */}
      {empresaData?.logomarca_sidebar_path && empresaData?.id && (
        <Box sx={{ display: 'flex', justifyContent: 'center', mb: 3, minHeight: 100 }}>
          <Box
            component="img"
            src={API_URL.startsWith('/') 
              ? `${API_URL}/sindicato/logo-sidebar/${empresaData.id}`
              : `${API_URL}/sindicato/logo-sidebar/${empresaData.id}`
            }
            alt={empresaData.nome_fantasia || empresaData.razao_social}
            sx={{
              maxWidth: 187.5, // 150 * 1.25
              maxHeight: 125, // 100 * 1.25
              width: 'auto',
              height: 'auto',
              objectFit: 'contain',
              display: 'block',
            }}
            crossOrigin="anonymous"
            onError={(e) => {
              console.error('Erro ao carregar logomarca:', e)
              console.error('URL tentada:', e.target.src)
              // Não esconder, apenas logar o erro para debug
            }}
          />
        </Box>
      )}

      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        {empresaData ? (
          <>
            A (O) <strong>{empresaData.nome_fantasia || empresaData.razao_social}</strong> convida você para efetivar seu cadastro em nosso sistema. Preencha os dados abaixo. Seu cadastro ficará pendente de aprovação do administrador.
          </>
        ) : (
          'Preencha os dados abaixo. Seu cadastro ficará pendente de aprovação do administrador.'
        )}
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {typeof error === 'string' ? error : JSON.stringify(error)}
        </Alert>
      )}

      <FormControl fullWidth margin="normal">
        <InputLabel>Empresa *</InputLabel>
        <Select
          value={empresaSelecionada}
          onChange={handleEmpresaChange}
          label="Empresa *"
          disabled={empresaFixa || loadingEmpresas || loading}
          required
        >
          {empresaFixa && empresaData ? (
            <MenuItem value={empresaData.id.toString()}>
              {empresaData.nome_fantasia || empresaData.razao_social}
            </MenuItem>
          ) : (
            empresas.map((empresa) => (
              <MenuItem key={empresa.id} value={empresa.id.toString()}>
                {empresa.nome_fantasia || empresa.razao_social}
              </MenuItem>
            ))
          )}
        </Select>
        {empresaFixa && (
          <Typography variant="caption" color="text.secondary" sx={{ mt: 0.5 }}>
            Empresa definida pelo link de convite
          </Typography>
        )}
      </FormControl>

      <TextField
        fullWidth
        label="Nome Completo"
        name="nome"
        value={formData.nome}
        onChange={handleChange}
        margin="normal"
        required
        autoFocus
      />

      <TextField
        fullWidth
        label="CPF"
        name="cpf"
        value={formData.cpf}
        onChange={(e) => {
          const formatted = formatCPF(e.target.value)
          handleChange({ target: { name: 'cpf', value: formatted } })
        }}
        margin="normal"
        required
        inputProps={{ maxLength: 14 }}
      />

      <TextField
        fullWidth
        label="Email"
        name="email"
        type="email"
        value={formData.email}
        onChange={handleChange}
        margin="normal"
        required
      />

      <TextField
        fullWidth
        label="Telefone"
        name="telefone"
        value={formData.telefone}
        onChange={(e) => {
          const formatted = formatPhone(e.target.value)
          handleChange({ target: { name: 'telefone', value: formatted } })
        }}
        margin="normal"
        required
        inputProps={{ maxLength: 15 }}
      />

      <TextField
        fullWidth
        label="Endereço"
        name="endereco"
        value={formData.endereco}
        onChange={handleChange}
        margin="normal"
        required
        multiline
        rows={2}
      />

      <TextField
        fullWidth
        type="date"
        label="Data de Nascimento *"
        name="data_nascimento"
        value={formData.data_nascimento}
        onChange={handleChange}
        margin="normal"
        required
        error={!!error && error.includes('Data de nascimento')}
        helperText={error && error.includes('Data de nascimento') ? error : ''}
        InputLabelProps={{ shrink: true }}
      />

      <FormControl fullWidth margin="normal">
        <InputLabel>Classe</InputLabel>
        <Select
          name="classe_id"
          value={formData.classe_id}
          onChange={handleChange}
          label="Classe"
          disabled={loadingClasses}
        >
          <MenuItem value="">Selecione uma classe</MenuItem>
          {classes.map((classe) => (
            <MenuItem key={classe.id} value={classe.id}>
              {classe.nome}
            </MenuItem>
          ))}
        </Select>
      </FormControl>

      <TextField
        fullWidth
        label="Senha"
        name="senha"
        type="password"
        value={formData.senha}
        onChange={handleChange}
        margin="normal"
        required
        helperText="Mínimo de 8 caracteres"
      />

      <TextField
        fullWidth
        label="Confirmar Senha"
        name="confirmarSenha"
        type="password"
        value={formData.confirmarSenha}
        onChange={handleChange}
        margin="normal"
        required
      />

      <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2, mt: 3 }}>
        <Button onClick={onClose} disabled={loading}>
          Cancelar
        </Button>
        <Button type="submit" variant="contained" disabled={loading}>
          {loading ? 'Cadastrando...' : 'Cadastrar'}
        </Button>
      </Box>
    </Box>
  )
}

export default CadastroPublico



