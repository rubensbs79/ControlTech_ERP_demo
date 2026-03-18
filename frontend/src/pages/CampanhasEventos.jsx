import React, { useState, useEffect } from 'react'
import {
  Container,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Button,
  IconButton,
  Box,
  Typography,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Grid,
  MenuItem,
  FormControl,
  InputLabel,
  Select,
  OutlinedInput,
  Checkbox,
  ListItemText,
} from '@mui/material'
import { Add, Edit, Delete, Link as LinkIcon, CheckCircle, Cancel, ContentCopy } from '@mui/icons-material'
import { campanhaEventoService } from '../services/campanhaEventoService'
import { categoriaService } from '../services/categoriaService'
import { Loading } from '../components/common/Loading'
import { formatDate } from '../utils/formatters'
import { toast } from 'react-toastify'
import { useSindicato } from '../context/SindicatoContext'
import { useAuth } from '../context/AuthContext'

const CampanhasEventos = () => {
  const { empresaIdSelecionada } = useSindicato()
  const { isMaster } = useAuth()
  const [campanhas, setCampanhas] = useState([])
  const [categorias, setCategorias] = useState([])
  const [loading, setLoading] = useState(true)
  const [openForm, setOpenForm] = useState(false)
  const [campanhaEditando, setCampanhaEditando] = useState(null)
  const [linkCurtoGerado, setLinkCurtoGerado] = useState('')
  const [formData, setFormData] = useState({
    nome: '',
    descricao: '',
    data_inicio: new Date().toISOString().split('T')[0],
    data_fim: '',
    valor_padrao: '',
    meta_valor: '',
    mostrar_progresso_meta: false,
    bloquear_quando_meta_atingida: false,
    categoria: [],
  })

  useEffect(() => {
    // Se for master mas ainda não tem empresa selecionada, aguardar
    if (isMaster() && !empresaIdSelecionada) {
      setLoading(false)
      return
    }
    carregarCampanhas()
    carregarCategorias()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [empresaIdSelecionada])

  const carregarCampanhas = async () => {
    setLoading(true)
    try {
      // Se for master, usar empresaIdSelecionada, senão usar null (backend usa empresa do usuário)
      const empresaId = (isMaster() && empresaIdSelecionada) ? Number(empresaIdSelecionada) : null
      const data = await campanhaEventoService.listar(null, empresaId, true)
      setCampanhas(data || [])
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao carregar campanhas')
      console.error('Erro ao carregar campanhas:', error)
      setCampanhas([])
    } finally {
      setLoading(false)
    }
  }

  const carregarCategorias = async () => {
    try {
      const data = await categoriaService.listarTodos()
      setCategorias(data)
    } catch (error) {
      console.error('Erro ao carregar categorias:', error)
    }
  }

  const copiarParaClipboard = async (text) => {
    try {
      // Verificar se o navegador suporta Clipboard API
      if (navigator.clipboard && navigator.clipboard.writeText) {
        try {
          await navigator.clipboard.writeText(text)
          return true
        } catch (clipboardError) {
          console.warn('Erro ao usar Clipboard API, tentando fallback:', clipboardError)
          // Se falhar, tentar o método fallback
        }
      }
      
      // Fallback para navegadores mais antigos ou quando Clipboard API falha
      const textArea = document.createElement('textarea')
      textArea.value = text
      textArea.style.position = 'fixed'
      textArea.style.left = '-9999px'
      textArea.style.top = '-9999px'
      textArea.style.opacity = '0'
      textArea.setAttribute('readonly', '')
      document.body.appendChild(textArea)
      
      // Selecionar o texto
      textArea.focus()
      textArea.select()
      textArea.setSelectionRange(0, text.length) // Para dispositivos móveis
      
      try {
        const successful = document.execCommand('copy')
        document.body.removeChild(textArea)
        return successful
      } catch (execError) {
        document.body.removeChild(textArea)
        console.error('Erro ao usar execCommand:', execError)
        return false
      }
    } catch (err) {
      console.error('Erro ao copiar para a área de transferência:', err)
      return false
    }
  }

  const handleNovo = () => {
    setCampanhaEditando(null)
    setFormData({
      nome: '',
      descricao: '',
      data_inicio: new Date().toISOString().split('T')[0],
      data_fim: '',
      valor_padrao: '',
      meta_valor: '',
      mostrar_progresso_meta: false,
      bloquear_quando_meta_atingida: false,
      categoria: [],
    })
    setOpenForm(true)
  }

  const handleEditar = (campanha) => {
    setCampanhaEditando(campanha)
    // Garantir que categoria seja um array de IDs
    let categoriaIds = []
    if (campanha.categoria) {
      if (Array.isArray(campanha.categoria)) {
        categoriaIds = campanha.categoria.map(cat => typeof cat === 'object' && cat.id ? cat.id : cat)
      }
    }
    setFormData({
      nome: campanha.nome || '',
      descricao: campanha.descricao || '',
      data_inicio: campanha.data_inicio || new Date().toISOString().split('T')[0],
      data_fim: campanha.data_fim || '',
      valor_padrao: campanha.valor_padrao?.toString() || '',
      meta_valor: campanha.meta_valor?.toString() || '',
      mostrar_progresso_meta: campanha.mostrar_progresso_meta || false,
      bloquear_quando_meta_atingida: campanha.bloquear_quando_meta_atingida || false,
      categoria: categoriaIds,
    })
    setOpenForm(true)
  }

  const handleSalvar = async () => {
    if (isMaster() && !empresaIdSelecionada) {
      toast.error('Selecione uma empresa primeiro')
      return
    }

    try {
      const dados = {
        ...formData,
        empresa_id: isMaster() ? Number(empresaIdSelecionada) : null, // Backend usa empresa do usuário se null
        valor_padrao: formData.valor_padrao ? parseFloat(formData.valor_padrao) : null,
        meta_valor: formData.meta_valor ? parseFloat(formData.meta_valor) : null,
        categoria: formData.categoria && formData.categoria.length > 0 ? formData.categoria : null,
      }

      if (campanhaEditando) {
        await campanhaEventoService.atualizar(campanhaEditando.id, dados)
        toast.success('Campanha atualizada com sucesso!')
      } else {
        await campanhaEventoService.criar(dados)
        toast.success('Campanha criada com sucesso!')
      }

      setOpenForm(false)
      setCampanhaEditando(null)
      carregarCampanhas()
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao salvar campanha')
      console.error('Erro:', error)
    }
  }

  const handleExcluir = async (campanha) => {
    if (!window.confirm(`Deseja realmente excluir a campanha "${campanha.nome}"?`)) {
      return
    }

    try {
      // Não há endpoint de exclusão, mas podemos encerrar
      await campanhaEventoService.encerrar(campanha.id)
      toast.success('Campanha encerrada com sucesso!')
      carregarCampanhas()
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao excluir campanha')
      console.error('Erro:', error)
    }
  }

  const handleCopiarLink = async (campanha) => {
    try {
      let slug = campanha.slug
      let link_token = campanha.link_token
      
      // Se não tem slug/token, buscar dados atualizados primeiro
      if (!slug || !link_token) {
        try {
          const campanhaAtualizada = await campanhaEventoService.buscar(campanha.id)
          slug = campanhaAtualizada.slug
          link_token = campanhaAtualizada.link_token
        } catch (error) {
          toast.error('Erro ao obter dados da campanha')
          console.error('Erro ao buscar campanha:', error)
          return
        }
      }
      
      if (!slug || !link_token) {
        toast.warning('Link público não disponível. Salve a campanha primeiro.')
        return
      }

      const baseUrl = window.location.origin
      const link = `${baseUrl}/contribuir/${slug}/${link_token}`
      
      console.log('Copiando link:', link)
      const success = await copiarParaClipboard(link)
      
      if (success) {
        toast.success('Link público copiado para a área de transferência!')
      } else {
        // Se falhar a cópia, mostrar o link para o usuário copiar manualmente
        toast.error('Não foi possível copiar automaticamente. Clique no link abaixo para selecionar e copiar manualmente.', { autoClose: 5000 })
        console.error('Link que deveria ser copiado:', link)
      }
    } catch (error) {
      toast.error('Erro ao copiar link')
      console.error('Erro ao copiar link_token:', error)
    }
  }

  const handleGerarCopiarLink = async () => {
    if (!campanhaEditando) return

    try {
      // Buscar dados atualizados da campanha
      const campanhaAtualizada = await campanhaEventoService.buscar(campanhaEditando.id)
      
      if (!campanhaAtualizada.slug || !campanhaAtualizada.link_token) {
        toast.warning('Salve a campanha primeiro para gerar o link público.')
        return
      }

      const baseUrl = window.location.origin
      const link = `${baseUrl}/contribuir/${campanhaAtualizada.slug}/${campanhaAtualizada.link_token}`
      
      console.log('Copiando link:', link)
      const success = await copiarParaClipboard(link)
      
      if (success) {
        toast.success('Link público copiado para a área de transferência!')
      } else {
        // Se falhar a cópia, mostrar o link para o usuário copiar manualmente
        toast.error('Não foi possível copiar automaticamente. O link está visível abaixo para copiar manualmente.', { autoClose: 5000 })
        console.error('Link que deveria ser copiado:', link)
      }
    } catch (error) {
      toast.error('Erro ao obter link público')
      console.error('Erro ao copiar link_token:', error)
    }
  }

  const handleGerarLinkCurto = async () => {
    if (!campanhaEditando) return

    try {
      const resultado = await campanhaEventoService.gerarLinkCurto(campanhaEditando.id)
      const linkCurto = `${window.location.origin}${resultado.link_curto}`

      // Guardar para exibir no campo de texto
      setLinkCurtoGerado(linkCurto)
      console.log('Link curto gerado:', linkCurto)
      toast.success('Link curto gerado. Copie pelo campo abaixo.')
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao gerar link curto')
      console.error('Erro ao gerar link curto:', error)
    }
  }

  const handleToggleStatus = async (campanha) => {
    try {
      if (campanha.status === 'ativa') {
        await campanhaEventoService.encerrar(campanha.id)
        toast.success('Campanha encerrada com sucesso!')
      } else {
        await campanhaEventoService.reativar(campanha.id)
        toast.success('Campanha reativada com sucesso!')
      }
      carregarCampanhas()
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao alterar status da campanha')
      console.error('Erro:', error)
    }
  }

  if (loading) {
    return <Loading />
  }

  return (
    <Container maxWidth="xl">
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
        <Typography variant="h4">Campanhas/Eventos</Typography>
        <Button variant="contained" startIcon={<Add />} onClick={handleNovo}>
          Nova Campanha
        </Button>
      </Box>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Nome</TableCell>
              <TableCell>Data Início</TableCell>
              <TableCell>Data Fim</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Padrão</TableCell>
              <TableCell>Ações</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {campanhas.map((campanha) => (
              <TableRow key={campanha.id}>
                <TableCell>
                  <Typography variant="body2" fontWeight="bold">
                    {campanha.nome}
                  </Typography>
                  {campanha.descricao && (
                    <Typography variant="caption" color="text.secondary">
                      {campanha.descricao.substring(0, 50)}...
                    </Typography>
                  )}
                </TableCell>
                <TableCell>{formatDate(campanha.data_inicio)}</TableCell>
                <TableCell>{campanha.data_fim ? formatDate(campanha.data_fim) : '-'}</TableCell>
                <TableCell>
                  <Chip
                    label={campanha.status === 'ativa' ? 'Ativa' : 'Encerrada'}
                    color={campanha.status === 'ativa' ? 'success' : 'default'}
                    size="small"
                  />
                </TableCell>
                <TableCell>
                  {campanha.is_padrao && (
                    <Chip label="Padrão" color="primary" size="small" />
                  )}
                </TableCell>
                <TableCell>
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    {campanha.slug && campanha.link_token && (
                      <IconButton
                        size="small"
                        onClick={() => handleCopiarLink(campanha)}
                        title="Copiar link público"
                        color="primary"
                      >
                        <LinkIcon />
                      </IconButton>
                    )}
                    <IconButton
                      size="small"
                      onClick={() => handleEditar(campanha)}
                      title="Editar"
                    >
                      <Edit />
                    </IconButton>
                    <IconButton
                      size="small"
                      onClick={() => handleToggleStatus(campanha)}
                      title={campanha.status === 'ativa' ? 'Encerrar' : 'Reativar'}
                      color={campanha.status === 'ativa' ? 'default' : 'success'}
                    >
                      {campanha.status === 'ativa' ? <Cancel /> : <CheckCircle />}
                    </IconButton>
                  </Box>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      <Dialog open={openForm} onClose={() => setOpenForm(false)} maxWidth="md" fullWidth>
        <DialogTitle>
          {campanhaEditando ? 'Editar Campanha' : 'Nova Campanha'}
        </DialogTitle>
        <DialogContent dividers>
          <Grid container spacing={2} sx={{ pt: 2 }}>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Nome"
                value={formData.nome}
                onChange={(e) => setFormData({ ...formData, nome: e.target.value })}
                required
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Descrição"
                multiline
                rows={3}
                value={formData.descricao}
                onChange={(e) => setFormData({ ...formData, descricao: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                type="date"
                label="Data Início"
                value={formData.data_inicio}
                onChange={(e) => setFormData({ ...formData, data_inicio: e.target.value })}
                required
                InputLabelProps={{ shrink: true }}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                type="date"
                label="Data Fim (Opcional)"
                value={formData.data_fim}
                onChange={(e) => setFormData({ ...formData, data_fim: e.target.value })}
                InputLabelProps={{ shrink: true }}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                type="number"
                label="Valor Padrão"
                value={formData.valor_padrao}
                onChange={(e) => setFormData({ ...formData, valor_padrao: e.target.value })}
                InputProps={{
                  startAdornment: <Typography sx={{ mr: 1 }}>R$</Typography>,
                }}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                type="number"
                label="Meta de Valor"
                value={formData.meta_valor}
                onChange={(e) => setFormData({ ...formData, meta_valor: e.target.value })}
                InputProps={{
                  startAdornment: <Typography sx={{ mr: 1 }}>R$</Typography>,
                }}
              />
            </Grid>
            <Grid item xs={12}>
              <FormControl fullWidth>
                <InputLabel id="categorias-select-label">Categorias</InputLabel>
                <Select
                  labelId="categorias-select-label"
                  multiple
                  value={formData.categoria || []}
                  onChange={(e) => {
                    const value = e.target.value
                    // Material-UI Select multiple sempre retorna um array
                    const selectedIds = typeof value === 'string' ? [] : value
                    setFormData({ ...formData, categoria: selectedIds })
                  }}
                  input={<OutlinedInput label="Categorias" />}
                  renderValue={(selected) => {
                    if (!selected || selected.length === 0) {
                      return 'Selecione uma ou mais categorias'
                    }
                    if (selected.length === 1) {
                      const cat = categorias.find(c => c.id === selected[0])
                      return cat ? cat.nome : ''
                    }
                    return `${selected.length} categorias selecionadas`
                  }}
                  MenuProps={{
                    PaperProps: {
                      style: {
                        maxHeight: 300,
                        width: 300,
                      },
                    },
                  }}
                >
                  {categorias.map((cat) => {
                    const isSelected = (formData.categoria || []).includes(cat.id)
                    return (
                      <MenuItem key={cat.id} value={cat.id}>
                        <Checkbox checked={isSelected} />
                        <ListItemText primary={cat.nome} />
                      </MenuItem>
                    )
                  })}
                </Select>
              </FormControl>
            </Grid>
            {campanhaEditando && (
              <Grid item xs={12}>
                <Box sx={{ p: 2, bgcolor: 'background.default', borderRadius: 1 }}>
                  <Typography variant="subtitle2" gutterBottom>
                    Link Público de Contribuição
                  </Typography>
                  {campanhaEditando.slug && campanhaEditando.link_token ? (
                    <>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mt: 1, mb: 2 }}>
                        <Typography variant="body2" sx={{ flex: 1, wordBreak: 'break-all' }}>
                          {window.location.origin}/contribuir/{campanhaEditando.slug}/{campanhaEditando.link_token}
                        </Typography>
                        <Button
                          variant="outlined"
                          size="small"
                          startIcon={<LinkIcon />}
                          onClick={handleGerarCopiarLink}
                        >
                          Copiar Link
                        </Button>
                      </Box>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                        <Button
                          variant="contained"
                          size="small"
                          startIcon={<ContentCopy />}
                          onClick={handleGerarLinkCurto}
                          color="primary"
                        >
                          Gerar Link Curto
                        </Button>
                        <Typography variant="caption" color="text.secondary">
                          Gera um link mais curto e mostra abaixo para copiar manualmente
                        </Typography>
                      </Box>
                      {linkCurtoGerado && (
                        <TextField
                          fullWidth
                          label="Link curto gerado"
                          value={linkCurtoGerado}
                          margin="dense"
                          InputProps={{
                            readOnly: true,
                          }}
                          helperText="Selecione e copie este link para compartilhar"
                        />
                      )}
                    </>
                  ) : (
                    <Typography variant="body2" color="text.secondary">
                      Salve a campanha para gerar o link público.
                    </Typography>
                  )}
                </Box>
              </Grid>
            )}
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenForm(false)}>Cancelar</Button>
          <Button onClick={handleSalvar} variant="contained">
            Salvar
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  )
}

export default CampanhasEventos

