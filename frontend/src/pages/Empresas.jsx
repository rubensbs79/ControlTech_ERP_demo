import React, { useState, useEffect } from 'react'
import {
  Container,
  Paper,
  TextField,
  Button,
  Typography,
  Box,
  Grid,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  IconButton,
  Chip,
} from '@mui/material'
import { Add as AddIcon, Edit as EditIcon } from '@mui/icons-material'
import { sindicatoService } from '../services/sindicatoService'
import { Loading } from '../components/common/Loading'
import { toast } from 'react-toastify'

const Empresas = () => {
  const [loading, setLoading] = useState(true)
  const [empresas, setEmpresas] = useState([])
  const [openDialog, setOpenDialog] = useState(false)
  const [formData, setFormData] = useState({
    razao_social: '',
    nome_fantasia: '',
    cnpj: '',
    endereco: '',
    email: '',
    telefone: '',
    valor_contribuicao_sugerido: 0,
    nome_menu_sindicato: 'Sindicato',
    nome_sistema: 'ERP Sindicato',
    email_smtp: '',
    senha_smtp: '',
    servidor_smtp: '',
    porta_smtp: '',
    usar_tls: true,
    nome_desenvolvedor: '',
    email_contato: '',
    telefone_contato: '',
  })

  const carregarEmpresas = async () => {
    setLoading(true)
    try {
      const data = await sindicatoService.listar()
      setEmpresas(data)
    } catch (error) {
      toast.error('Erro ao carregar empresas')
      console.error('Erro ao carregar empresas:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    carregarEmpresas()
  }, [])

  const handleAbrirDialog = () => {
    setFormData({
      razao_social: '',
      nome_fantasia: '',
      cnpj: '',
      endereco: '',
      email: '',
      telefone: '',
      valor_contribuicao_sugerido: 0,
      nome_menu_sindicato: 'Sindicato',
      nome_sistema: 'ERP Sindicato',
      email_smtp: '',
      senha_smtp: '',
      servidor_smtp: '',
      porta_smtp: '',
      usar_tls: true,
      nome_desenvolvedor: '',
      email_contato: '',
      telefone_contato: '',
    })
    setOpenDialog(true)
  }

  const handleFecharDialog = () => {
    setOpenDialog(false)
  }

  const handleChange = (field) => (e) => {
    const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value
    setFormData({ ...formData, [field]: value })
  }

  const handleSalvar = async () => {
    try {
      // Validar campos obrigatórios
      if (!formData.razao_social || !formData.nome_fantasia || !formData.cnpj || 
          !formData.endereco || !formData.email || !formData.telefone) {
        toast.error('Preencha todos os campos obrigatórios')
        return
      }

      await sindicatoService.criar(formData)
      toast.success('Empresa criada com sucesso!')
      setOpenDialog(false)
      carregarEmpresas()
    } catch (error) {
      const errorMsg = error.response?.data?.detail || 'Erro ao criar empresa'
      toast.error(errorMsg)
      console.error('Erro ao criar empresa:', error)
    }
  }

  if (loading) {
    return <Loading />
  }

  return (
    <Container maxWidth="lg">
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
        <Typography variant="h4">Gerenciar Empresas</Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={handleAbrirDialog}
        >
          Nova Empresa
        </Button>
      </Box>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>ID</TableCell>
              <TableCell>Nome Fantasia</TableCell>
              <TableCell>Razão Social</TableCell>
              <TableCell>CNPJ</TableCell>
              <TableCell>Email</TableCell>
              <TableCell>Telefone</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {empresas.length === 0 ? (
              <TableRow>
                <TableCell colSpan={6} align="center">
                  Nenhuma empresa cadastrada
                </TableCell>
              </TableRow>
            ) : (
              empresas.map((empresa) => (
                <TableRow key={empresa.id}>
                  <TableCell>{empresa.id}</TableCell>
                  <TableCell>{empresa.nome_fantasia}</TableCell>
                  <TableCell>{empresa.razao_social}</TableCell>
                  <TableCell>{empresa.cnpj}</TableCell>
                  <TableCell>{empresa.email}</TableCell>
                  <TableCell>{empresa.telefone}</TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </TableContainer>

      <Dialog open={openDialog} onClose={handleFecharDialog} maxWidth="md" fullWidth>
        <DialogTitle>Criar Nova Empresa</DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2 }}>
            <Grid container spacing={2}>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Razão Social *"
                  value={formData.razao_social}
                  onChange={handleChange('razao_social')}
                  required
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Nome Fantasia *"
                  value={formData.nome_fantasia}
                  onChange={handleChange('nome_fantasia')}
                  required
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="CNPJ *"
                  value={formData.cnpj}
                  onChange={handleChange('cnpj')}
                  required
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Telefone *"
                  value={formData.telefone}
                  onChange={handleChange('telefone')}
                  required
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Email *"
                  type="email"
                  value={formData.email}
                  onChange={handleChange('email')}
                  required
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Endereço *"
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
                  label="Valor Contribuição Sugerido"
                  type="number"
                  value={formData.valor_contribuicao_sugerido}
                  onChange={handleChange('valor_contribuicao_sugerido')}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Nome Menu"
                  value={formData.nome_menu_sindicato}
                  onChange={handleChange('nome_menu_sindicato')}
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Nome do Sistema"
                  value={formData.nome_sistema}
                  onChange={handleChange('nome_sistema')}
                />
              </Grid>
              <Grid item xs={12}>
                <Typography variant="subtitle2" sx={{ mt: 2, mb: 1 }}>
                  Configurações SMTP (Opcional)
                </Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Email SMTP"
                  type="email"
                  value={formData.email_smtp}
                  onChange={handleChange('email_smtp')}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Senha SMTP"
                  type="password"
                  value={formData.senha_smtp}
                  onChange={handleChange('senha_smtp')}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Servidor SMTP"
                  value={formData.servidor_smtp}
                  onChange={handleChange('servidor_smtp')}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Porta SMTP"
                  type="number"
                  value={formData.porta_smtp}
                  onChange={handleChange('porta_smtp')}
                />
              </Grid>
              <Grid item xs={12}>
                <Typography variant="subtitle2" sx={{ mt: 2, mb: 1 }}>
                  Informações de Contato (Opcional)
                </Typography>
              </Grid>
              <Grid item xs={12} sm={4}>
                <TextField
                  fullWidth
                  label="Nome Desenvolvedor"
                  value={formData.nome_desenvolvedor}
                  onChange={handleChange('nome_desenvolvedor')}
                />
              </Grid>
              <Grid item xs={12} sm={4}>
                <TextField
                  fullWidth
                  label="Email Contato"
                  type="email"
                  value={formData.email_contato}
                  onChange={handleChange('email_contato')}
                />
              </Grid>
              <Grid item xs={12} sm={4}>
                <TextField
                  fullWidth
                  label="Telefone Contato"
                  value={formData.telefone_contato}
                  onChange={handleChange('telefone_contato')}
                />
              </Grid>
            </Grid>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleFecharDialog}>Cancelar</Button>
          <Button variant="contained" onClick={handleSalvar}>
            Criar Empresa
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  )
}

export default Empresas






