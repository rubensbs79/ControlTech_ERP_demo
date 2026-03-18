import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  Container,
  Paper,
  TextField,
  Button,
  Grid,
  Typography,
  Box,
  MenuItem,
  InputAdornment,
  CircularProgress,
} from '@mui/material'
import { contribuicaoPublicaService } from '../services/contribuicaoPublicaService'
import { toast } from 'react-toastify'

const ContribuirPublico = () => {
  const { slug, token } = useParams()
  const navigate = useNavigate()
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [campanha, setCampanha] = useState(null)
  const [usuarioExistente, setUsuarioExistente] = useState(null)
  const [buscandoUsuario, setBuscandoUsuario] = useState(false)
  const [formData, setFormData] = useState({
    email: '',
    nome: '',
    cpf_cnpj: '',
    telefone: '',
    endereco: '',
    data_nascimento: '',
    classe_id: '',
    categoria_id: '',
    valor: '',
    data_pagamento: new Date().toISOString().split('T')[0],
    forma_pagamento_id: '',
    observacoes: '',
    comprovante: null,
  })
  const [errors, setErrors] = useState({})
  const [comprovanteObrigatorio, setComprovanteObrigatorio] = useState(true)

  useEffect(() => {
    carregarDadosCampanha()
  }, [slug, token])

  const carregarDadosCampanha = async () => {
    try {
      const dados = await contribuicaoPublicaService.obterDadosCampanha(slug, token)
      setCampanha(dados)
      setComprovanteObrigatorio(dados.comprovante_obrigatorio || true)
      
      // Definir PIX como padrão se disponível
      const pixFormaPagamento = dados.formas_pagamento?.find(
        fp => fp.nome.toLowerCase() === 'pix'
      )
      const formaPagamentoPadrao = pixFormaPagamento || dados.formas_pagamento?.[0]
      
      // Verificar se a categoria_id atual está na lista de categorias disponíveis
      const categoriaIdsDisponiveis = dados.categorias?.map(c => c.id.toString()) || []
      const categoriaIdAtual = formData.categoria_id
      const categoriaIdValido = categoriaIdAtual && categoriaIdsDisponiveis.includes(categoriaIdAtual.toString())
      
      setFormData(prev => ({
        ...prev,
        forma_pagamento_id: formaPagamentoPadrao?.id?.toString() || '',
        valor: dados.valor_padrao?.toString() || '',
        categoria_id: categoriaIdValido ? categoriaIdAtual : '', // Resetar se não estiver disponível
      }))
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao carregar dados da campanha')
      console.error('Erro ao carregar campanha:', error)
    } finally {
      setLoading(false)
    }
  }

  const validateEmail = (email) => {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    return re.test(email)
  }

  const verificarUsuarioExistente = async (email) => {
    if (!email || !validateEmail(email)) {
      return
    }

    setBuscandoUsuario(true)
    try {
      const usuario = await contribuicaoPublicaService.buscarUsuarioPorEmail(slug, token, email)
      
      if (usuario) {
        setUsuarioExistente(usuario)
        // Preencher dados do usuário
        setFormData(prev => ({
          ...prev,
          nome: usuario.nome || prev.nome,
          cpf_cnpj: usuario.cpf || prev.cpf_cnpj,
          telefone: usuario.telefone || prev.telefone,
          endereco: usuario.endereco || prev.endereco,
          data_nascimento: usuario.data_nascimento || prev.data_nascimento,
          classe_id: usuario.classe_id?.toString() || prev.classe_id,
        }))
        toast.info('Dados do usuário carregados com sucesso!')
      } else {
        setUsuarioExistente(null)
      }
    } catch (error) {
      // Usuário não encontrado é normal, não precisa mostrar erro
      if (error.response?.status !== 404) {
        console.error('Erro ao buscar usuário:', error)
      }
      setUsuarioExistente(null)
    } finally {
      setBuscandoUsuario(false)
    }
  }

  const handleChange = (field) => (e) => {
    if (field === 'comprovante') {
      setFormData({ ...formData, comprovante: e.target.files[0] })
      setErrors({ ...errors, comprovante: null })
    } else {
      setFormData({ ...formData, [field]: e.target.value })
      setErrors({ ...errors, [field]: null })
    }
  }

  const validateForm = () => {
    const newErrors = {}

    if (!formData.email || !validateEmail(formData.email)) {
      newErrors.email = 'Email inválido'
    }
    if (!formData.nome || formData.nome.trim().length < 3) {
      newErrors.nome = 'Nome deve ter pelo menos 3 caracteres'
    }
    if (!formData.cpf_cnpj || (formData.cpf_cnpj.replace(/\D/g, '').length !== 11 && formData.cpf_cnpj.replace(/\D/g, '').length !== 14)) {
      newErrors.cpf_cnpj = 'CPF/CNPJ inválido'
    }
    if (!formData.telefone || formData.telefone.length < 10) {
      newErrors.telefone = 'Telefone inválido'
    }
    if (!formData.endereco || formData.endereco.trim().length < 5) {
      newErrors.endereco = 'Endereço deve ter pelo menos 5 caracteres'
    }
    if (!formData.categoria_id) {
      newErrors.categoria_id = 'Selecione uma categoria'
    }
    if (!formData.valor || parseFloat(formData.valor) <= 0) {
      newErrors.valor = 'Valor deve ser maior que zero'
    }
    if (!formData.data_pagamento) {
      newErrors.data_pagamento = 'Data de pagamento é obrigatória'
    }
    if (comprovanteObrigatorio && !formData.comprovante) {
      newErrors.comprovante = 'Comprovante é obrigatório'
    }

    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = async (e) => {
    e.preventDefault()

    if (!validateForm()) {
      toast.error('Por favor, preencha todos os campos obrigatórios corretamente')
      return
    }

    setSubmitting(true)

    try {
      const dados = {
        nome: formData.nome,
        email: formData.email,
        cpf: formData.cpf_cnpj.replace(/\D/g, ''),
        telefone: formData.telefone,
        endereco: formData.endereco,
        data_nascimento: formData.data_nascimento || null,
        classe_id: formData.classe_id ? parseInt(formData.classe_id) : null,
        categoria_id: parseInt(formData.categoria_id),
        valor: formData.valor,
        data_pagamento: formData.data_pagamento,
        forma_pagamento_id: formData.forma_pagamento_id ? parseInt(formData.forma_pagamento_id) : null,
        observacoes: formData.observacoes || null,
        comprovante: formData.comprovante,
      }

      await contribuicaoPublicaService.enviarContribuicao(slug, token, dados)
      toast.success('Contribuição enviada com sucesso! Aguarde a aprovação.')
      
      // Limpar formulário
      setFormData({
        email: '',
        nome: '',
        cpf_cnpj: '',
        telefone: '',
        endereco: '',
        data_nascimento: '',
        classe_id: '',
        categoria_id: '',
        valor: '',
        data_pagamento: new Date().toISOString().split('T')[0],
        forma_pagamento_id: campanha?.formas_pagamento?.find(fp => fp.nome.toLowerCase() === 'pix')?.id?.toString() || campanha?.formas_pagamento?.[0]?.id?.toString() || '',
        observacoes: '',
        comprovante: null,
      })
      setUsuarioExistente(null)
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao enviar contribuição')
      console.error('Erro ao enviar contribuição:', error)
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) {
    return (
      <Container maxWidth="md" sx={{ mt: 4, display: 'flex', justifyContent: 'center' }}>
        <CircularProgress />
      </Container>
    )
  }

  if (!campanha) {
    return (
      <Container maxWidth="md" sx={{ mt: 4 }}>
        <Paper sx={{ p: 3 }}>
          <Typography variant="h5" color="error">
            Campanha não encontrada ou inativa
          </Typography>
        </Paper>
      </Container>
    )
  }

  return (
    <Container maxWidth="md" sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 4 }}>
        <Typography variant="h4" gutterBottom>
          {campanha.nome}
        </Typography>
        {campanha.descricao && (
          <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
            {campanha.descricao}
          </Typography>
        )}

        <form onSubmit={handleSubmit}>
          <Grid container spacing={2}>
            {/* Email - PRIMEIRO CAMPO */}
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                type="email"
                label="E-mail"
                value={formData.email}
                onChange={handleChange('email')}
                onBlur={(e) => {
                  const email = e.target.value.trim()
                  if (email && validateEmail(email)) {
                    verificarUsuarioExistente(email)
                  }
                }}
                required
                error={!!errors.email}
                helperText={errors.email || (buscandoUsuario ? 'Buscando usuário...' : '')}
                InputProps={{
                  endAdornment: buscandoUsuario && <CircularProgress size={20} />,
                }}
              />
            </Grid>

            {/* Nome */}
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Nome Completo"
                value={formData.nome}
                onChange={handleChange('nome')}
                required
                error={!!errors.nome}
                helperText={errors.nome}
              />
            </Grid>

            {/* CPF/CNPJ */}
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="CPF/CNPJ"
                value={formData.cpf_cnpj}
                onChange={handleChange('cpf_cnpj')}
                required
                error={!!errors.cpf_cnpj}
                helperText={errors.cpf_cnpj}
              />
            </Grid>

            {/* Telefone */}
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Telefone"
                value={formData.telefone}
                onChange={handleChange('telefone')}
                required
                error={!!errors.telefone}
                helperText={errors.telefone}
              />
            </Grid>

            {/* Endereço */}
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Endereço"
                value={formData.endereco}
                onChange={handleChange('endereco')}
                required
                error={!!errors.endereco}
                helperText={errors.endereco}
              />
            </Grid>

            {/* Data de Nascimento */}
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                type="date"
                label="Data de Nascimento (Opcional)"
                value={formData.data_nascimento}
                onChange={handleChange('data_nascimento')}
                InputLabelProps={{ shrink: true }}
              />
            </Grid>

            {/* Classe */}
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                select
                label="Classe (Opcional)"
                value={formData.classe_id}
                onChange={handleChange('classe_id')}
                disabled={usuarioExistente?.tem_classe || false}
                helperText={usuarioExistente?.tem_classe ? 'Usuário já possui classe atribuída' : ''}
              >
                {campanha.classes?.map((classe) => (
                  <MenuItem key={classe.id} value={classe.id.toString()}>
                    {classe.nome}
                  </MenuItem>
                ))}
              </TextField>
            </Grid>

            {/* Categoria */}
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                select
                label="Categoria"
                value={formData.categoria_id || ''}
                onChange={handleChange('categoria_id')}
                required
                error={!!errors.categoria_id}
                helperText={errors.categoria_id || (campanha?.categorias?.length === 0 ? 'Nenhuma categoria disponível' : '')}
                disabled={!campanha?.categorias || campanha.categorias.length === 0}
              >
                {campanha?.categorias && campanha.categorias.length > 0 ? (
                  campanha.categorias.map((categoria) => (
                    <MenuItem key={categoria.id} value={categoria.id.toString()}>
                      {categoria.nome}
                    </MenuItem>
                  ))
                ) : (
                  <MenuItem disabled value="">
                    Nenhuma categoria disponível
                  </MenuItem>
                )}
              </TextField>
            </Grid>

            {/* Forma de Pagamento */}
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                select
                label="Forma de Pagamento"
                value={formData.forma_pagamento_id}
                onChange={handleChange('forma_pagamento_id')}
              >
                {campanha.formas_pagamento?.map((fp) => (
                  <MenuItem key={fp.id} value={fp.id.toString()}>
                    {fp.nome}
                  </MenuItem>
                ))}
              </TextField>
            </Grid>

            {/* Valor */}
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                type="number"
                label="Valor"
                value={formData.valor}
                onChange={handleChange('valor')}
                required
                error={!!errors.valor}
                helperText={errors.valor}
                InputProps={{
                  startAdornment: <InputAdornment position="start">R$</InputAdornment>,
                }}
              />
            </Grid>

            {/* Data de Pagamento */}
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                type="date"
                label="Data do Pagamento"
                value={formData.data_pagamento}
                onChange={handleChange('data_pagamento')}
                required
                error={!!errors.data_pagamento}
                helperText={errors.data_pagamento}
                InputLabelProps={{ shrink: true }}
              />
            </Grid>

            {/* Comprovante */}
            <Grid item xs={12}>
              <TextField
                fullWidth
                label={`Comprovante (PDF ou JPG, máx 1MB)${comprovanteObrigatorio ? '' : ' (Opcional)'}`}
                type="file"
                onChange={handleChange('comprovante')}
                inputProps={{ accept: '.pdf,.jpg,.jpeg' }}
                helperText={comprovanteObrigatorio ? 'Comprovante obrigatório para novas contribuições' : 'Comprovante opcional - você pode anexar posteriormente'}
                error={!!errors.comprovante}
              />
            </Grid>

            {/* Observações */}
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Observações (Opcional)"
                multiline
                rows={3}
                value={formData.observacoes}
                onChange={handleChange('observacoes')}
              />
            </Grid>

            {/* Botões */}
            <Grid item xs={12}>
              <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end', mt: 2 }}>
                <Button
                  type="submit"
                  variant="contained"
                  color="primary"
                  disabled={submitting}
                  size="large"
                >
                  {submitting ? 'Enviando...' : 'Enviar Contribuição'}
                </Button>
              </Box>
            </Grid>
          </Grid>
        </form>
      </Paper>
    </Container>
  )
}

export default ContribuirPublico

