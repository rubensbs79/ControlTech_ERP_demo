import React, { useEffect, useState } from 'react'
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  TextField,
  Button,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material'
import {
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts'
import { dashboardService } from '../services/dashboardService'
import { campanhaEventoService } from '../services/campanhaEventoService'
import { Loading } from '../components/common/Loading'
import { formatCurrency } from '../utils/formatters'
import dayjs from 'dayjs'
import MetricCard from '../components/dashboard/MetricCard'

const COLORS = ['#1976D2', '#764BA2', '#4CAF50', '#FF9800', '#F44336', '#2196F3']

const Dashboard = () => {
  const [metricas, setMetricas] = useState(null)
  const [graficoMensal, setGraficoMensal] = useState([])
  const [graficoCategoria, setGraficoCategoria] = useState([])
  const [graficoStatus, setGraficoStatus] = useState([])
  const [loading, setLoading] = useState(true)
  // Meu Dashboard: não filtrar por data por padrão (mostrar todas as contribuições do usuário)
  const [dataInicio, setDataInicio] = useState('')
  const [dataFim, setDataFim] = useState('')
  const [campanhaEventoId, setCampanhaEventoId] = useState('')
  const [campanhas, setCampanhas] = useState([])

  const carregarCampanhas = async () => {
    try {
      const data = await campanhaEventoService.listarAtivas(null)
      setCampanhas(data || [])
    } catch (error) {
      console.error('Erro ao carregar campanhas:', error)
    }
  }

  const carregarDados = async () => {
    setLoading(true)
    try {
      // Meu Dashboard: sempre filtrar apenas pelo usuário atual
      // Não passar empresa_id nem classe_ids - o backend já filtra por usuário
      // Converter strings vazias para null para não filtrar por data
      const campanhaIdParam = campanhaEventoId ? Number(campanhaEventoId) : null
      const dataInicioParam = dataInicio && dataInicio.trim() !== '' ? dataInicio : null
      const dataFimParam = dataFim && dataFim.trim() !== '' ? dataFim : null
      const [metricasData, mensalData, categoriaData, statusData] = await Promise.all([
        dashboardService.obterMetricas(dataInicioParam, dataFimParam, null, null, campanhaIdParam),
        dashboardService.obterGraficoMensal(dataInicioParam, dataFimParam, null, null, campanhaIdParam),
        dashboardService.obterGraficoCategoria(dataInicioParam, dataFimParam, null, null, campanhaIdParam),
        dashboardService.obterGraficoStatus(dataInicioParam, dataFimParam, null, null, campanhaIdParam),
      ])
      
      setMetricas(metricasData)
      setGraficoMensal(mensalData.dados || [])
      setGraficoCategoria(categoriaData.dados || [])
      setGraficoStatus(statusData.dados || [])
    } catch (error) {
      console.error('Erro ao carregar dados:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    carregarCampanhas()
  }, [])

  useEffect(() => {
    carregarDados()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dataInicio, dataFim, campanhaEventoId])

  const handleFiltrar = () => {
    carregarDados()
  }

  if (loading) {
    return <Loading />
  }

  return (
    <Container maxWidth="xl" sx={{ py: 3 }}>
      <Box sx={{ mb: 3 }}>
        <Typography variant="h4" gutterBottom className="text-gradient-primary">
          Meu Dashboard
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Visão geral das suas contribuições
        </Typography>
      </Box>

      {/* Filtros */}
      <Paper 
        className="glass-card"
        sx={{ 
          p: 3, 
          mb: 3,
          background: 'linear-gradient(145deg, rgba(255, 255, 255, 0.9) 0%, rgba(248, 250, 252, 0.9) 100%)',
        }}
      >
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} sm={6} md={4}>
            <TextField
              fullWidth
              label="Data Início"
              type="date"
              value={dataInicio}
              onChange={(e) => setDataInicio(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={4}>
            <TextField
              fullWidth
              label="Data Fim"
              type="date"
              value={dataFim}
              onChange={(e) => setDataFim(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <FormControl fullWidth>
              <InputLabel id="campanha-select-label">Campanha/Evento</InputLabel>
              <Select
                labelId="campanha-select-label"
                value={campanhaEventoId}
                onChange={(e) => setCampanhaEventoId(e.target.value)}
                label="Campanha/Evento"
              >
                <MenuItem value="">
                  <em>Todas as Campanhas</em>
                </MenuItem>
                {campanhas.map((campanha) => (
                  <MenuItem key={campanha.id} value={campanha.id.toString()}>
                    {campanha.nome} {campanha.is_padrao ? '(Padrão)' : ''}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={1}>
            <Button
              fullWidth
              variant="contained"
              onClick={handleFiltrar}
              sx={{ height: '56px' }}
            >
              Filtrar
            </Button>
          </Grid>
        </Grid>
      </Paper>

      {/* Métricas */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Total Arrecadado"
            value={formatCurrency(metricas?.total_arrecadado || 0)}
            color="primary"
            delay={0}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Aprovado"
            value={formatCurrency(metricas?.total_aprovado || 0)}
            color="success"
            delay={100}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Pendente"
            value={formatCurrency(metricas?.total_pendente || 0)}
            color="warning"
            delay={200}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Qtd. Contribuições"
            value={metricas?.quantidade_contribuicoes || 0}
            color="info"
            gradient={false}
            delay={300}
            textColor="#000000"
          />
        </Grid>
      </Grid>

      {/* Gráficos */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <Paper 
            className="glass-card fade-in"
            sx={{ 
              p: 3,
              background: 'linear-gradient(145deg, rgba(255, 255, 255, 0.95) 0%, rgba(248, 250, 252, 0.95) 100%)',
            }}
          >
            <Typography variant="h6" gutterBottom className="text-gradient-primary" sx={{ fontWeight: 600 }}>
              Contribuições por Mês
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={graficoMensal}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
                <XAxis dataKey="mes" />
                <YAxis />
                <Tooltip formatter={(value) => formatCurrency(value)} />
                <Legend />
                <Line 
                  type="monotone" 
                  dataKey="valor" 
                  stroke="#1976D2" 
                  strokeWidth={2}
                  dot={{ fill: '#1976D2', r: 4 }}
                  name="Valor" 
                />
              </LineChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>
        <Grid item xs={12} md={4}>
          <Paper 
            className="glass-card fade-in"
            sx={{ 
              p: 3,
              background: 'linear-gradient(145deg, rgba(255, 255, 255, 0.95) 0%, rgba(248, 250, 252, 0.95) 100%)',
            }}
          >
            <Typography variant="h6" gutterBottom className="text-gradient-primary" sx={{ fontWeight: 600 }}>
              Por Categoria
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={graficoCategoria}
                  dataKey="valor"
                  nameKey="categoria"
                  cx="50%"
                  cy="50%"
                  outerRadius={80}
                  label
                >
                  {graficoCategoria.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => formatCurrency(value)} />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>
        <Grid item xs={12}>
          <Paper 
            className="glass-card fade-in"
            sx={{ 
              p: 3,
              background: 'linear-gradient(145deg, rgba(255, 255, 255, 0.95) 0%, rgba(248, 250, 252, 0.95) 100%)',
            }}
          >
            <Typography variant="h6" gutterBottom className="text-gradient-primary" sx={{ fontWeight: 600 }}>
              Por Status
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={graficoStatus}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
                <XAxis dataKey="status" />
                <YAxis />
                <Tooltip formatter={(value) => formatCurrency(value)} />
                <Legend />
                <Bar 
                  dataKey="quantidade" 
                  fill="url(#gradientBar)" 
                  name="Quantidade"
                  radius={[8, 8, 0, 0]}
                >
                  <defs>
                    <linearGradient id="gradientBar" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#1976D2" />
                      <stop offset="100%" stopColor="#764BA2" />
                    </linearGradient>
                  </defs>
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>
      </Grid>
    </Container>
  )
}

export default Dashboard
