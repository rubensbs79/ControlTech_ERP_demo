import React, { useState } from 'react'
import {
  Drawer,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Divider,
  Box,
  Collapse,
} from '@mui/material'
import {
  Dashboard as DashboardIcon,
  People as PeopleIcon,
  Payment as PaymentIcon,
  Receipt as ReceiptIcon,
  Business as BusinessIcon,
  TableChart as TableChartIcon,
  AccountBalanceWallet as AccountBalanceWalletIcon,
  History as HistoryIcon,
  Settings as SettingsIcon,
  Book as BookIcon,
  Assessment as AssessmentIcon,
  BusinessCenter as BusinessCenterIcon,
  AccountBalance as AccountBalanceIcon,
  RequestPage as RequestPageIcon,
  ExpandLess,
  ExpandMore,
  SystemUpdateAlt as SystemUpdateAltIcon,
} from '@mui/icons-material'
import { useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { useSindicato } from '../../context/SindicatoContext'
import LogoImage from './LogoImage'

const drawerWidth = 240

// menuItems será definido dentro do componente para usar os nomes dinâmicos

export const Sidebar = () => {
  const navigate = useNavigate()
  const location = useLocation()
  const { isAdmin, isMaster, user } = useAuth()
  const { nomeMenuSindicato, nomeBotaoContribuicoes, nomeBotaoMinhasContribuicoes, logomarcaSidebarPath } = useSindicato()
  const [relatoriosOpen, setRelatoriosOpen] = useState(false)
  const [financeiroOpen, setFinanceiroOpen] = useState(false)
  
  // Verificar se é master, admin ou gerente
  const tipo = user?.tipo_usuario || user?.tipo_usuario_str || ''
  const podeVerAdmin = isMaster() || tipo === 'admin' || tipo === 'gerente'
  const podeVerFinanceiro = isMaster() || tipo === 'admin'

  const menuItems = [
    { text: 'Meu Dashboard', icon: <DashboardIcon />, path: '/', admin: false },
    { text: nomeBotaoMinhasContribuicoes || 'Minhas Contribuições', icon: <ReceiptIcon />, path: '/minhas-contribuicoes', admin: false },
  ]

  // Itens de relatórios
  const relatoriosItems = [
    { text: 'Livro Caixa', icon: <BookIcon />, path: '/livro-caixa', admin: true },
    { text: nomeBotaoContribuicoes || 'Contribuições', icon: <PaymentIcon />, path: '/relatorios/contribuicoes', admin: true },
    { text: 'Despesas', icon: <AccountBalanceWalletIcon />, path: '/relatorios/despesas', admin: true },
    { text: 'Aniversariantes', icon: <PeopleIcon />, path: '/relatorios/aniversariantes', admin: true },
  ]

  const adminMenuItems = [
    { text: 'Dashboard Administrativo', icon: <DashboardIcon />, path: '/dashboard-admin', admin: true },
    { text: 'Usuários', icon: <PeopleIcon />, path: '/usuarios', admin: true },
    { text: nomeBotaoContribuicoes || 'Contribuições', icon: <PaymentIcon />, path: '/contribuicoes', admin: true },
    { text: 'Campanhas/Eventos', icon: <AssessmentIcon />, path: '/campanhas-eventos', admin: true },
    { text: 'Despesas', icon: <AccountBalanceWalletIcon />, path: '/despesas', admin: true },
    { text: nomeMenuSindicato, icon: <BusinessIcon />, path: '/sindicato', admin: true },
    { text: 'Tabelas', icon: <TableChartIcon />, path: '/tabelas', admin: true },
    { text: 'Logs de Exclusão', icon: <HistoryIcon />, path: '/logs-exclusao', admin: true },
    { text: 'Parâmetros do Sistema', icon: <SettingsIcon />, path: '/parametros-sistema', admin: true },
  ]

  const masterMenuItems = [
    { text: 'Gerenciar Empresas', icon: <BusinessCenterIcon />, path: '/empresas', master: true },
  ]

  const handleNavigation = (path) => {
    navigate(path)
  }

  const handleRelatoriosToggle = () => {
    setRelatoriosOpen(!relatoriosOpen)
  }

  const handleFinanceiroToggle = () => {
    setFinanceiroOpen(!financeiroOpen)
  }

  const financeiroItems = [
    { text: 'Contas a Receber', icon: <RequestPageIcon />, path: '/financeiro/contas-a-receber' },
    { text: 'Clientes', icon: <PeopleIcon />, path: '/financeiro/clientes' },
    { text: 'Contas a Pagar', icon: <AccountBalanceWalletIcon />, path: '/financeiro/contas-a-pagar' },
  ]

  // Verificar se algum item de relatórios está ativo para abrir o menu
  const isRelatorioActive = relatoriosItems.some(item => location.pathname === item.path)
  const isFinanceiroActive = financeiroItems.some(item => location.pathname === item.path)

  // Abrir menu de relatórios se um item estiver ativo
  React.useEffect(() => {
    if (isRelatorioActive && !relatoriosOpen) {
      setRelatoriosOpen(true)
    }
    if (isFinanceiroActive && !financeiroOpen) {
      setFinanceiroOpen(true)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [location.pathname])
  
  const allMenuItems = podeVerAdmin
    ? [...menuItems, ...adminMenuItems, ...(isMaster() ? masterMenuItems : [])] 
    : menuItems

  return (
    <Drawer
      variant="permanent"
      sx={{
        width: drawerWidth,
        flexShrink: 0,
        '& .MuiDrawer-paper': {
          width: drawerWidth,
          boxSizing: 'border-box',
          background: 'linear-gradient(145deg, rgba(255, 255, 255, 0.9) 0%, rgba(248, 250, 252, 0.9) 100%)',
          backdropFilter: 'blur(10px)',
          WebkitBackdropFilter: 'blur(10px)',
          borderRight: '1px solid rgba(255, 255, 255, 0.2)',
          boxShadow: '0 10px 25px rgba(0, 0, 0, 0.1)',
        },
      }}
    >
      <Box sx={{ overflow: 'auto' }}>
        {/* Logomarca do Sidebar acima do primeiro item */}
        {logomarcaSidebarPath && (
          <Box
            sx={{
              display: 'flex',
              justifyContent: 'center',
              alignItems: 'center',
              p: 2,
              mb: 1,
              width: '100%',
            }}
          >
            <LogoImage
              logomarcaPath={logomarcaSidebarPath}
              sx={{
                maxWidth: 'calc(100% - 32px)',
                maxHeight: '140px',
                width: 'auto',
                height: 'auto',
                objectFit: 'contain',
              }}
            />
          </Box>
        )}
        
        {logomarcaSidebarPath && <Divider sx={{ mb: 1, mx: 2 }} />}
        
        <List>
          {allMenuItems.map((item) => {
            if (item.admin && !podeVerAdmin) return null
            if (item.master && !isMaster()) return null
            return (
              <ListItem key={item.path} disablePadding>
                <ListItemButton
                  selected={location.pathname === item.path}
                  onClick={() => handleNavigation(item.path)}
                  sx={{
                    margin: '4px 8px',
                    borderRadius: '8px',
                    transition: 'all 250ms ease',
                    '&.Mui-selected': {
                      background: 'linear-gradient(135deg, #1976D2 0%, #764BA2 100%)',
                      color: 'white',
                      '& .MuiListItemIcon-root': {
                        color: 'white',
                      },
                      '&:hover': {
                        background: 'linear-gradient(135deg, #1565C0 0%, #5E3C82 100%)',
                      },
                    },
                    '&:hover': {
                      background: 'rgba(25, 118, 210, 0.1)',
                      transform: 'translateX(4px)',
                    },
                  }}
                >
                  <ListItemIcon sx={{
                    color: location.pathname === item.path ? 'white' : '#1976D2',
                  }}>
                    {item.icon}
                  </ListItemIcon>
                  <ListItemText 
                    primary={item.text}
                    primaryTypographyProps={{
                      fontWeight: location.pathname === item.path ? 600 : 400,
                    }}
                  />
                </ListItemButton>
              </ListItem>
            )
          })}
          
          {/* Menu Relatórios (apenas para admin/gerente/master) */}
          {podeVerAdmin && (
            <>
              <ListItem disablePadding>
                <ListItemButton
                  onClick={handleRelatoriosToggle}
                  sx={{
                    margin: '4px 8px',
                    borderRadius: '8px',
                    transition: 'all 250ms ease',
                    '&:hover': {
                      background: 'rgba(25, 118, 210, 0.1)',
                      transform: 'translateX(4px)',
                    },
                  }}
                >
                  <ListItemIcon sx={{ color: '#1976D2' }}>
                    <AssessmentIcon />
                  </ListItemIcon>
                  <ListItemText 
                    primary="Relatórios"
                    primaryTypographyProps={{
                      fontWeight: 400,
                    }}
                  />
                  {relatoriosOpen ? <ExpandLess /> : <ExpandMore />}
                </ListItemButton>
              </ListItem>
              <Collapse in={relatoriosOpen} timeout="auto" unmountOnExit>
                <List component="div" disablePadding>
                  {relatoriosItems.map((item) => (
                    <ListItem key={item.path} disablePadding>
                      <ListItemButton
                        selected={location.pathname === item.path}
                        onClick={() => handleNavigation(item.path)}
                        sx={{
                          margin: '4px 8px 4px 32px',
                          borderRadius: '8px',
                          transition: 'all 250ms ease',
                          '&.Mui-selected': {
                            background: 'linear-gradient(135deg, #1976D2 0%, #764BA2 100%)',
                            color: 'white',
                            '& .MuiListItemIcon-root': {
                              color: 'white',
                            },
                            '&:hover': {
                              background: 'linear-gradient(135deg, #1565C0 0%, #5E3C82 100%)',
                            },
                          },
                          '&:hover': {
                            background: 'rgba(25, 118, 210, 0.1)',
                            transform: 'translateX(4px)',
                          },
                        }}
                      >
                        <ListItemIcon sx={{
                          color: location.pathname === item.path ? 'white' : '#1976D2',
                          minWidth: '40px',
                        }}>
                          {item.icon}
                        </ListItemIcon>
                        <ListItemText 
                          primary={item.text}
                          primaryTypographyProps={{
                            fontWeight: location.pathname === item.path ? 600 : 400,
                          }}
                        />
                      </ListItemButton>
                    </ListItem>
                  ))}
                </List>
              </Collapse>
            </>
          )}

          {/* Menu Financeiro (apenas para master/admin) */}
          {podeVerFinanceiro && (
            <>
              <ListItem disablePadding>
                <ListItemButton
                  onClick={handleFinanceiroToggle}
                  sx={{
                    margin: '4px 8px',
                    borderRadius: '8px',
                    transition: 'all 250ms ease',
                    '&:hover': {
                      background: 'rgba(25, 118, 210, 0.1)',
                      transform: 'translateX(4px)',
                    },
                  }}
                >
                  <ListItemIcon sx={{ color: '#1976D2' }}>
                    <AccountBalanceIcon />
                  </ListItemIcon>
                  <ListItemText 
                    primary="Financeiro"
                    primaryTypographyProps={{
                      fontWeight: 400,
                    }}
                  />
                  {financeiroOpen ? <ExpandLess /> : <ExpandMore />}
                </ListItemButton>
              </ListItem>
              <Collapse in={financeiroOpen} timeout="auto" unmountOnExit>
                <List component="div" disablePadding>
                  {financeiroItems.map((item) => (
                    <ListItem key={item.path} disablePadding>
                      <ListItemButton
                        selected={location.pathname === item.path}
                        onClick={() => handleNavigation(item.path)}
                        sx={{
                          margin: '4px 8px 4px 32px',
                          borderRadius: '8px',
                          transition: 'all 250ms ease',
                          '&.Mui-selected': {
                            background: 'linear-gradient(135deg, #1976D2 0%, #764BA2 100%)',
                            color: 'white',
                            '& .MuiListItemIcon-root': {
                              color: 'white',
                            },
                            '&:hover': {
                              background: 'linear-gradient(135deg, #1565C0 0%, #5E3C82 100%)',
                            },
                          },
                          '&:hover': {
                            background: 'rgba(25, 118, 210, 0.1)',
                            transform: 'translateX(4px)',
                          },
                        }}
                      >
                        <ListItemIcon sx={{
                          color: location.pathname === item.path ? 'white' : '#1976D2',
                          minWidth: '40px',
                        }}>
                          {item.icon}
                        </ListItemIcon>
                        <ListItemText 
                          primary={item.text}
                          primaryTypographyProps={{
                            fontWeight: location.pathname === item.path ? 600 : 400,
                          }}
                        />
                      </ListItemButton>
                    </ListItem>
                  ))}
                </List>
              </Collapse>
            </>
          )}

          {isMaster() && (
            <>
              <Divider sx={{ my: 1, mx: 2 }} />
              <ListItem disablePadding>
                <ListItemButton
                  selected={location.pathname === '/atualizacoes'}
                  onClick={() => handleNavigation('/atualizacoes')}
                  sx={{
                    margin: '4px 8px',
                    borderRadius: '8px',
                    transition: 'all 250ms ease',
                    '&.Mui-selected': {
                      background: 'linear-gradient(135deg, #1976D2 0%, #764BA2 100%)',
                      color: 'white',
                      '& .MuiListItemIcon-root': { color: 'white' },
                      '&:hover': {
                        background: 'linear-gradient(135deg, #1565C0 0%, #5E3C82 100%)',
                      },
                    },
                    '&:hover': {
                      background: 'rgba(25, 118, 210, 0.1)',
                      transform: 'translateX(4px)',
                    },
                  }}
                >
                  <ListItemIcon
                    sx={{
                      color: location.pathname === '/atualizacoes' ? 'white' : '#1976D2',
                    }}
                  >
                    <SystemUpdateAltIcon />
                  </ListItemIcon>
                  <ListItemText
                    primary="Atualizações"
                    primaryTypographyProps={{
                      fontWeight: location.pathname === '/atualizacoes' ? 600 : 400,
                    }}
                  />
                </ListItemButton>
              </ListItem>
            </>
          )}
        </List>
      </Box>
    </Drawer>
  )
}

