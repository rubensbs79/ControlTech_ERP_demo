import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { Box } from '@mui/material'
import { useAuth } from './context/AuthContext'
import { PrivateRoute } from './components/common/PrivateRoute'
import { Header } from './components/common/Header'
import { Sidebar } from './components/common/Sidebar'
import { Loading } from './components/common/Loading'
import { useSessionControl } from './hooks/useSessionControl'
import { EmpresaSelectorGate } from './components/common/EmpresaSelectorGate'

// Pages
import Login from './pages/Login'
import RecuperarSenha from './pages/RecuperarSenha'
import Dashboard from './pages/Dashboard'
import DashboardAdmin from './pages/DashboardAdmin'
import Usuarios from './pages/Usuarios'
import Contribuicoes from './pages/Contribuicoes'
import MinhasContribuicoes from './pages/MinhasContribuicoes'
import Sindicato from './pages/Sindicato'
import Perfil from './pages/Perfil'
import Despesas from './pages/Despesas'
import Tabelas from './pages/Tabelas'
import LogsExclusao from './pages/LogsExclusao'
import ParametrosSistema from './pages/ParametrosSistema'
import LivroCaixa from './pages/LivroCaixa'
import RelatorioContribuicoes from './pages/RelatorioContribuicoes'
import RelatorioDespesas from './pages/RelatorioDespesas'
import RelatorioAniversariantes from './pages/RelatorioAniversariantes'
import Empresas from './pages/Empresas'
import CampanhasEventos from './pages/CampanhasEventos'
import ContribuirPublico from './pages/ContribuirPublico'
import RedirectLinkCurto from './pages/RedirectLinkCurto'
import ContasAReceber from './pages/ContasAReceber'
import ContasAPagar from './pages/ContasAPagar'
import FinanceiroClientes from './pages/FinanceiroClientes'
import Atualizacoes from './pages/Atualizacoes'

function App() {
  const { isAuthenticated, loading } = useAuth()
  useSessionControl()

  if (loading) {
    return <Loading />
  }

  if (!isAuthenticated) {
    return (
      <Routes caseSensitive={false}>
        <Route path="/login" element={<Login />} />
        <Route path="/recuperar-senha" element={<RecuperarSenha />} />
        <Route path="/contribuir/:slug/:token" element={<ContribuirPublico />} />
        <Route path="/c/:codigo" element={<RedirectLinkCurto />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    )
  }

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      <Sidebar />
      <Box sx={{ flexGrow: 1, display: 'flex', flexDirection: 'column' }}>
        <Header />
        <EmpresaSelectorGate />
        <Box
          component="main"
          sx={{
            flexGrow: 1,
            p: 3,
            marginTop: '64px',
            backgroundColor: '#f5f5f5',
            minHeight: 'calc(100vh - 64px)',
          }}
        >
        <Routes caseSensitive={false}>
          <Route
            path="/"
            element={
              <PrivateRoute>
                <Dashboard />
              </PrivateRoute>
            }
          />
          <Route
            path="/dashboard-admin"
            element={
              <PrivateRoute requireAdmin>
                <DashboardAdmin />
              </PrivateRoute>
            }
          />
          <Route
            path="/usuarios"
            element={
              <PrivateRoute requireAdmin>
                <Usuarios />
              </PrivateRoute>
            }
          />
          <Route
            path="/contribuicoes"
            element={
              <PrivateRoute requireAdmin>
                <Contribuicoes />
              </PrivateRoute>
            }
          />
          <Route
            path="/minhas-contribuicoes"
            element={
              <PrivateRoute>
                <MinhasContribuicoes />
              </PrivateRoute>
            }
          />
          <Route
            path="/sindicato"
            element={
              <PrivateRoute requireAdmin>
                <Sindicato />
              </PrivateRoute>
            }
          />
          <Route
            path="/empresas"
            element={
              <PrivateRoute requireMaster>
                <Empresas />
              </PrivateRoute>
            }
          />
          <Route
            path="/campanhas-eventos"
            element={
              <PrivateRoute requireAdmin>
                <CampanhasEventos />
              </PrivateRoute>
            }
          />
          <Route
            path="/despesas"
            element={
              <PrivateRoute requireAdmin>
                <Despesas />
              </PrivateRoute>
            }
          />
          <Route
            path="/tabelas"
            element={
              <PrivateRoute requireAdmin>
                <Tabelas />
              </PrivateRoute>
            }
          />
          <Route
            path="/logs-exclusao"
            element={
              <PrivateRoute requireAdmin>
                <LogsExclusao />
              </PrivateRoute>
            }
          />
          <Route
            path="/parametros-sistema"
            element={
              <PrivateRoute requireAdmin>
                <ParametrosSistema />
              </PrivateRoute>
            }
          />
          <Route
            path="/livro-caixa"
            element={
              <PrivateRoute requireAdmin>
                <LivroCaixa />
              </PrivateRoute>
            }
          />
          <Route
            path="/relatorios/contribuicoes"
            element={
              <PrivateRoute requireAdmin>
                <RelatorioContribuicoes />
              </PrivateRoute>
            }
          />
          <Route
            path="/relatorios/despesas"
            element={
              <PrivateRoute requireAdmin>
                <RelatorioDespesas />
              </PrivateRoute>
            }
          />
          <Route
            path="/relatorios/aniversariantes"
            element={
              <PrivateRoute requireAdmin>
                <RelatorioAniversariantes />
              </PrivateRoute>
            }
          />
          <Route
            path="/financeiro/contas-a-receber"
            element={
              <PrivateRoute requireAdminOrMaster>
                <ContasAReceber />
              </PrivateRoute>
            }
          />
          <Route
            path="/financeiro/clientes"
            element={
              <PrivateRoute requireAdminOrMaster>
                <FinanceiroClientes />
              </PrivateRoute>
            }
          />
          <Route
            path="/financeiro/contas-a-pagar"
            element={
              <PrivateRoute requireAdminOrMaster>
                <ContasAPagar />
              </PrivateRoute>
            }
          />
          <Route
            path="/atualizacoes"
            element={
              <PrivateRoute requireMaster>
                <Atualizacoes />
              </PrivateRoute>
            }
          />
          <Route
            path="/perfil"
            element={
              <PrivateRoute>
                <Perfil />
              </PrivateRoute>
            }
          />
          <Route path="/contribuir/:slug/:token" element={<ContribuirPublico />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
        </Box>
      </Box>
    </Box>
  )
}

export default App

