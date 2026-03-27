import React, { useState, useEffect } from 'react'
import {
  AppBar,
  Toolbar,
  Typography,
  Button,
  Box,
  Avatar,
  Menu,
  MenuItem,
  IconButton,
  Select,
  FormControl,
} from '@mui/material'
import {
  AccountCircle,
  Logout,
  Settings,
} from '@mui/icons-material'
import { useAuth } from '../../context/AuthContext'
import { useSindicato } from '../../context/SindicatoContext'
import { useNavigate } from 'react-router-dom'
import { sindicatoService } from '../../services/sindicatoService'
import LogoImage from './LogoImage'
import InfoSistemaDialog from './InfoSistemaDialog'

export const Header = () => {
  const { user, logout, isAdmin, isMaster } = useAuth()
  const { nomeSistema, logomarcaPath, carregarSindicato, empresaIdSelecionada, setEmpresaIdSelecionada } = useSindicato()
  const navigate = useNavigate()
  const [anchorEl, setAnchorEl] = React.useState(null)
  const [infoDialogOpen, setInfoDialogOpen] = React.useState(false)
  const [empresas, setEmpresas] = useState([])
  const [empresaSelecionadaLocal, setEmpresaSelecionadaLocal] = useState(null)

  const handleMenu = (event) => {
    setAnchorEl(event.currentTarget)
  }

  const handleClose = () => {
    setAnchorEl(null)
  }

  const handleLogout = async () => {
    await logout()
    navigate('/login')
    handleClose()
  }

  const handleProfile = () => {
    navigate('/perfil')
    handleClose()
  }

  // Carregar lista de empresas se for master
  useEffect(() => {
    if (isMaster()) {
      const carregarEmpresas = async () => {
        try {
          const data = await sindicatoService.listar()
          setEmpresas(data)
          const ids = new Set((data || []).map((e) => Number(e.id)))
          // Sincronizar empresa selecionada local com contexto
          // SEMPRE usar o valor do contexto, que vem do localStorage
          if (empresaIdSelecionada) {
            // Se empresa selecionada não existir mais, limpar para o gate obrigar seleção
            if (!ids.has(Number(empresaIdSelecionada))) {
              setEmpresaIdSelecionada(null)
              setEmpresaSelecionadaLocal(null)
              return
            }
            setEmpresaSelecionadaLocal(empresaIdSelecionada)
          } else if (data.length > 0) {
            // Só definir primeira empresa se realmente não houver nenhuma selecionada
            // Verificar localStorage diretamente
            const saved = localStorage.getItem('empresaIdSelecionada')
            if (!saved) {
              const primeiraEmpresaId = data[0].id
              setEmpresaSelecionadaLocal(primeiraEmpresaId)
              setEmpresaIdSelecionada(primeiraEmpresaId)
              await carregarSindicato(primeiraEmpresaId)
            }
          }
        } catch (error) {
          console.error('Erro ao carregar empresas:', error)
        }
      }
      carregarEmpresas()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isMaster])
  
  // Sincronizar empresaSelecionadaLocal quando empresaIdSelecionada mudar
  useEffect(() => {
    if (empresaIdSelecionada) {
      setEmpresaSelecionadaLocal(empresaIdSelecionada)
    }
  }, [empresaIdSelecionada])

  const handleEmpresaChange = async (event) => {
    const empresaId = Number(event.target.value)
    // Atualizar contexto primeiro (isso também salva no localStorage)
    setEmpresaIdSelecionada(empresaId)
    setEmpresaSelecionadaLocal(empresaId)
    // Recarregar dados da empresa selecionada
    await carregarSindicato(empresaId)
    // Disparar evento customizado para outros componentes se atualizarem
    window.dispatchEvent(new CustomEvent('empresaSelecionadaChanged', { detail: { empresaId } }))
  }

  return (
    <AppBar 
      position="fixed"
      sx={{
        width: { xs: '100%', sm: 'calc(100% - 240px)' },
        left: { xs: 0, sm: '240px' },
        right: 0,
        zIndex: (theme) => theme.zIndex.drawer + 1,
        background: 'linear-gradient(135deg, #667EEA 0%, #764BA2 100%)',
        backdropFilter: 'blur(10px)',
        WebkitBackdropFilter: 'blur(10px)',
        boxShadow: '0 10px 25px rgba(0, 0, 0, 0.1)',
        transition: 'width 250ms ease, left 250ms ease',
      }}
    >
      <Toolbar sx={{ px: { xs: 1, sm: 2 } }}>
        <Box sx={{ 
          flexGrow: 1,
          display: 'flex',
          alignItems: 'center',
          gap: 1.5,
        }}>
          {logomarcaPath && (
            <Box
              onClick={() => setInfoDialogOpen(true)}
              sx={{
                cursor: 'pointer',
                '&:hover': {
                  opacity: 0.8,
                },
              }}
            >
              <LogoImage
                logomarcaPath={logomarcaPath}
                sx={{
                  height: { xs: 24, sm: 28 },
                  width: { xs: 24, sm: 28 },
                  objectFit: 'contain',
                  backgroundColor: 'rgba(255, 255, 255, 0.1)',
                  borderRadius: '4px',
                  p: 0.25,
                  flexShrink: 0,
                  display: 'block',
                }}
              />
            </Box>
          )}
          <Typography 
            variant="h6" 
            component="div" 
            sx={{ 
              fontWeight: 600,
              color: 'white',
              fontSize: { xs: '1rem', sm: '1.25rem' },
            }}
          >
            {nomeSistema}
          </Typography>
        </Box>
        <Box sx={{ 
          display: 'flex', 
          alignItems: 'center', 
          gap: { xs: 1, sm: 2 },
        }}>
          {isMaster() && empresas.length > 0 && (
            <FormControl 
              size="small" 
              sx={{ 
                minWidth: 200,
                backgroundColor: 'rgba(255, 255, 255, 0.1)',
                borderRadius: 1,
                '& .MuiOutlinedInput-notchedOutline': {
                  borderColor: 'rgba(255, 255, 255, 0.3)',
                },
                '& .MuiSelect-select': {
                  color: 'white',
                  padding: '8px 14px',
                },
                '& .MuiSvgIcon-root': {
                  color: 'white',
                },
              }}
            >
              <Select
                value={empresaSelecionadaLocal || empresaIdSelecionada || empresas[0]?.id || ''}
                onChange={handleEmpresaChange}
                displayEmpty
                sx={{
                  color: 'white',
                  '&:before': {
                    borderColor: 'rgba(255, 255, 255, 0.3)',
                  },
                  '&:hover:before': {
                    borderColor: 'rgba(255, 255, 255, 0.5)',
                  },
                }}
              >
                {empresas.map((empresa) => (
                  <MenuItem key={empresa.id} value={empresa.id}>
                    {empresa.nome_fantasia}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          )}
          <Typography 
            variant="body2" 
            sx={{ 
              display: { xs: 'none', sm: 'block' },
              color: 'white',
            }}
          >
            {user?.nome}
          </Typography>
          <IconButton
            size="large"
            aria-label="account of current user"
            aria-controls="menu-appbar"
            aria-haspopup="true"
            onClick={handleMenu}
            color="inherit"
            sx={{
              '&:hover': {
                backgroundColor: 'rgba(255, 255, 255, 0.1)',
              }
            }}
          >
            <Avatar sx={{ width: { xs: 28, sm: 32 }, height: { xs: 28, sm: 32 } }}>
              {user?.nome?.charAt(0).toUpperCase()}
            </Avatar>
          </IconButton>
          <Menu
            id="menu-appbar"
            anchorEl={anchorEl}
            anchorOrigin={{
              vertical: 'bottom',
              horizontal: 'right',
            }}
            keepMounted
            transformOrigin={{
              vertical: 'top',
              horizontal: 'right',
            }}
            open={Boolean(anchorEl)}
            onClose={handleClose}
          >
            <MenuItem onClick={handleProfile}>
              <Settings sx={{ mr: 1 }} /> Perfil
            </MenuItem>
            <MenuItem onClick={handleLogout}>
              <Logout sx={{ mr: 1 }} /> Sair
            </MenuItem>
          </Menu>
        </Box>
      </Toolbar>
      
      <InfoSistemaDialog 
        open={infoDialogOpen} 
        onClose={() => setInfoDialogOpen(false)} 
      />
    </AppBar>
  )
}

