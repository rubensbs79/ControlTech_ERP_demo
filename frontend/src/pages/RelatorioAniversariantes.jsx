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
  TextField,
  Box,
  Typography,
  Grid,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  ButtonGroup,
  OutlinedInput,
  Checkbox,
  ListItemText,
  FormControlLabel,
} from '@mui/material'
import { relatorioAniversariantesService } from '../services/relatorioAniversariantesService'
import classeService from '../services/classeService'
import { sindicatoService } from '../services/sindicatoService'
import { useAuth } from '../context/AuthContext'
import { useSindicato } from '../context/SindicatoContext'
import { Loading } from '../components/common/Loading'
import { toast } from 'react-toastify'
import { Download as DownloadIcon, ArrowUpward, ArrowDownward } from '@mui/icons-material'
import LogoImage from '../components/common/LogoImage'

const MESES = [
  { value: 1, label: 'Janeiro' },
  { value: 2, label: 'Fevereiro' },
  { value: 3, label: 'Março' },
  { value: 4, label: 'Abril' },
  { value: 5, label: 'Maio' },
  { value: 6, label: 'Junho' },
  { value: 7, label: 'Julho' },
  { value: 8, label: 'Agosto' },
  { value: 9, label: 'Setembro' },
  { value: 10, label: 'Outubro' },
  { value: 11, label: 'Novembro' },
  { value: 12, label: 'Dezembro' },
]

const RelatorioAniversariantes = () => {
  const { isMaster } = useAuth()
  const { empresaIdSelecionada, sindicato, logomarcaPath, logomarcaSidebarPath } = useSindicato()
  const [mes, setMes] = useState(new Date().getMonth() + 1) // Mês atual (1-12)
  const [ano, setAno] = useState(new Date().getFullYear())
  const [empresaId, setEmpresaId] = useState(null)
  const [apenasAtivos, setApenasAtivos] = useState(true)
  const [classeIds, setClasseIds] = useState([])
  const [ordenacao, setOrdenacao] = useState('data') // 'nome' ou 'data'
  const [incluirEmail, setIncluirEmail] = useState(true)
  const [incluirTelefone, setIncluirTelefone] = useState(true)
  const [loading, setLoading] = useState(false)
  const [dados, setDados] = useState(null)
  const [classes, setClasses] = useState([])
  const [empresas, setEmpresas] = useState([])

  useEffect(() => {
    carregarClasses()
    if (isMaster()) {
      carregarEmpresas()
    }
  }, [])

  useEffect(() => {
    if (isMaster() && empresaIdSelecionada) {
      setEmpresaId(Number(empresaIdSelecionada))
    }
  }, [empresaIdSelecionada, isMaster])

  const carregarClasses = async () => {
    try {
      const data = await classeService.listar()
      setClasses(data)
    } catch (error) {
      console.error('Erro ao carregar classes:', error)
    }
  }

  const carregarEmpresas = async () => {
    try {
      const data = await sindicatoService.listar()
      setEmpresas(data)
    } catch (error) {
      console.error('Erro ao carregar empresas:', error)
    }
  }

  const handleBuscar = async () => {
    if (!mes) {
      toast.error('Selecione o mês')
      return
    }

    setLoading(true)
    try {
      const params = {
        mes,
        ano,
        apenas_ativos: apenasAtivos,
        ordenacao,
      }

      if (isMaster() && empresaId) {
        params.empresa_id = empresaId
      }

      if (classeIds && classeIds.length > 0) {
        params.classe_ids = classeIds
      }

      const data = await relatorioAniversariantesService.obter(params)
      setDados(data)
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao carregar relatório')
      console.error('Erro:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleExportarCSV = async () => {
    if (!mes) {
      toast.error('Selecione o mês')
      return
    }

    try {
      setLoading(true)
      const params = {
        mes,
        ano,
        apenas_ativos: apenasAtivos,
        ordenacao,
        incluir_email: incluirEmail,
        incluir_telefone: incluirTelefone,
      }

      if (isMaster() && empresaId) {
        params.empresa_id = empresaId
      }

      if (classeIds && classeIds.length > 0) {
        params.classe_ids = classeIds
      }

      const blob = await relatorioAniversariantesService.exportarCSV(params)
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `relatorio_aniversariantes_${mes.toString().padStart(2, '0')}_${ano}.csv`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
      toast.success('Relatório CSV exportado com sucesso!')
    } catch (error) {
      toast.error('Erro ao exportar CSV')
      console.error('Erro ao exportar CSV:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleExportarPDF = async () => {
    if (!mes) {
      toast.error('Selecione o mês')
      return
    }

    try {
      setLoading(true)
      const params = {
        mes,
        ano,
        apenas_ativos: apenasAtivos,
        ordenacao,
        incluir_email: incluirEmail,
        incluir_telefone: incluirTelefone,
      }

      if (isMaster() && empresaId) {
        params.empresa_id = empresaId
      }

      if (classeIds && classeIds.length > 0) {
        params.classe_ids = classeIds
      }

      const blob = await relatorioAniversariantesService.exportarPDF(params)
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `relatorio_aniversariantes_${mes.toString().padStart(2, '0')}_${ano}.pdf`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
      toast.success('Relatório PDF exportado com sucesso!')
    } catch (error) {
      toast.error('Erro ao exportar PDF')
      console.error('Erro ao exportar PDF:', error)
    } finally {
      setLoading(false)
    }
  }

  const formatarDataAniversario = (dataNascimento) => {
    if (!dataNascimento) return '-'
    const data = new Date(dataNascimento)
    return `${data.getDate().toString().padStart(2, '0')}/${(data.getMonth() + 1).toString().padStart(2, '0')}`
  }

  if (loading && !dados) {
    return <Loading />
  }

  return (
    <Container maxWidth="xl">
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" gutterBottom>
          Relatório de Aniversariantes
        </Typography>
        <ButtonGroup variant="contained" disabled={loading || !dados}>
          <Button onClick={handleExportarCSV} startIcon={<DownloadIcon />}>
            Exportar CSV
          </Button>
          <Button onClick={handleExportarPDF} startIcon={<DownloadIcon />}>
            Exportar PDF
          </Button>
        </ButtonGroup>
      </Box>

      {/* Filtros */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} sm={6} md={2}>
            <FormControl fullWidth>
              <InputLabel>Mês</InputLabel>
              <Select
                value={mes}
                label="Mês"
                onChange={(e) => setMes(e.target.value)}
              >
                {MESES.map((m) => (
                  <MenuItem key={m.value} value={m.value}>
                    {m.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <TextField
              fullWidth
              label="Ano"
              type="number"
              value={ano}
              onChange={(e) => setAno(Number(e.target.value))}
              InputLabelProps={{ shrink: true }}
            />
          </Grid>
          {isMaster() && (
            <Grid item xs={12} sm={6} md={2}>
              <FormControl fullWidth>
                <InputLabel>Empresa</InputLabel>
                <Select
                  value={empresaId || ''}
                  label="Empresa"
                  onChange={(e) => setEmpresaId(e.target.value ? Number(e.target.value) : null)}
                >
                  <MenuItem value="">Todas</MenuItem>
                  {empresas.map((emp) => (
                    <MenuItem key={emp.id} value={emp.id}>
                      {emp.nome_fantasia || emp.razao_social}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
          )}
          <Grid item xs={12} sm={6} md={2}>
            <FormControl fullWidth>
              <InputLabel>Ordenação</InputLabel>
              <Select
                value={ordenacao}
                label="Ordenação"
                onChange={(e) => setOrdenacao(e.target.value)}
              >
                <MenuItem value="nome">Por Nome</MenuItem>
                <MenuItem value="data">Por Data</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <FormControl fullWidth>
              <InputLabel id="classes-select-label">Classes</InputLabel>
              <Select
                labelId="classes-select-label"
                multiple
                value={classeIds}
                onChange={(e) => {
                  const value = e.target.value
                  const selectedIds = typeof value === 'string' ? [] : value
                  setClasseIds(selectedIds)
                }}
                input={<OutlinedInput label="Classes" />}
                renderValue={(selected) => {
                  if (!selected || selected.length === 0) {
                    return 'Todas'
                  }
                  if (selected.length === 1) {
                    const classe = classes.find(c => c.id === selected[0])
                    return classe ? classe.nome : ''
                  }
                  return `${selected.length} classes selecionadas`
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
                {classes.map((classe) => {
                  const isSelected = classeIds.some(id => id === classe.id)
                  return (
                    <MenuItem key={classe.id} value={classe.id}>
                      <Checkbox checked={isSelected} />
                      <ListItemText primary={classe.nome} />
                    </MenuItem>
                  )
                })}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <FormControlLabel
              control={
                <Checkbox
                  checked={apenasAtivos}
                  onChange={(e) => setApenasAtivos(e.target.checked)}
                />
              }
              label="Apenas Ativos"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <Button
              variant="contained"
              onClick={handleBuscar}
              disabled={loading}
              fullWidth
            >
              Buscar
            </Button>
          </Grid>
        </Grid>

        {/* Opções de exportação */}
        <Box sx={{ mt: 2, display: 'flex', gap: 2 }}>
          <FormControlLabel
            control={
              <Checkbox
                checked={incluirEmail}
                onChange={(e) => setIncluirEmail(e.target.checked)}
              />
            }
            label="Incluir Email na Exportação"
          />
          <FormControlLabel
            control={
              <Checkbox
                checked={incluirTelefone}
                onChange={(e) => setIncluirTelefone(e.target.checked)}
              />
            }
            label="Incluir Telefone na Exportação"
          />
        </Box>
      </Paper>

      {/* Resultados */}
      {dados && (
        <Paper sx={{ p: 3 }}>
          {/* Cabeçalho com Logo e Informações da Empresa */}
          <Box sx={{ mb: 3, borderBottom: '2px solid #e0e0e0', pb: 2 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2, justifyContent: 'space-between' }}>
              {/* Bloco esquerdo: logo da empresa (Sidebar) + nomes */}
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, flex: 1 }}>
                {logomarcaSidebarPath && (
                  <LogoImage
                    logomarcaPath={logomarcaSidebarPath}
                    sx={{
                      maxHeight: 80,
                      maxWidth: 200,
                      objectFit: 'contain',
                    }}
                  />
                )}
                <Box sx={{ flex: 1 }}>
                  {sindicato?.razao_social && (
                    <Typography variant="h5" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                      {sindicato.razao_social}
                    </Typography>
                  )}
                  {sindicato?.nome_fantasia && (
                    <Typography variant="h6" color="text.secondary" sx={{ mb: 1 }}>
                      {sindicato.nome_fantasia}
                    </Typography>
                  )}
                </Box>
              </Box>
              {/* Bloco direito: logomarca do sistema */}
              {logomarcaPath && (
                <LogoImage
                  logomarcaPath={logomarcaPath}
                  sx={{
                    maxHeight: 60,
                    maxWidth: 160,
                    objectFit: 'contain',
                  }}
                />
              )}
            </Box>
            <Typography variant="h5" sx={{ fontWeight: 'bold', color: '#1976D2', mt: 2 }}>
              RELATÓRIO DE ANIVERSARIANTES DO MÊS
            </Typography>
            <Typography variant="h6" sx={{ mt: 1, color: '#424242' }}>
              {dados.mes_nome}/{dados.ano} - {dados.total_aniversariantes} Aniversariante(s)
            </Typography>
          </Box>

          {dados.aniversariantes && dados.aniversariantes.length > 0 ? (
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        Nome
                        {ordenacao === 'nome' && (
                          ordenacao === 'nome' ? <ArrowUpward fontSize="small" /> : <ArrowDownward fontSize="small" />
                        )}
                      </Box>
                    </TableCell>
                    <TableCell>Data Aniversário</TableCell>
                    <TableCell>Idade a Completar</TableCell>
                    <TableCell>Classe</TableCell>
                    {incluirEmail && <TableCell>Email</TableCell>}
                    {incluirTelefone && <TableCell>Telefone</TableCell>}
                  </TableRow>
                </TableHead>
                <TableBody>
                  {dados.aniversariantes.map((aniversariante) => (
                    <TableRow key={aniversariante.id}>
                      <TableCell>{aniversariante.nome}</TableCell>
                      <TableCell>{formatarDataAniversario(aniversariante.data_nascimento)}</TableCell>
                      <TableCell>{aniversariante.idade_completar} anos</TableCell>
                      <TableCell>{aniversariante.classe_nome || '-'}</TableCell>
                      {incluirEmail && <TableCell>{aniversariante.email}</TableCell>}
                      {incluirTelefone && <TableCell>{aniversariante.telefone}</TableCell>}
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          ) : (
            <Typography variant="body1" color="text.secondary">
              Nenhum aniversariante encontrado para o mês selecionado.
            </Typography>
          )}
        </Paper>
      )}
    </Container>
  )
}

export default RelatorioAniversariantes

