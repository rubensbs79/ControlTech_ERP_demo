import React, { useState, useEffect, useRef } from 'react'
import { Box, Button, Paper, Typography, IconButton } from '@mui/material'
import CloseIcon from '@mui/icons-material/Close'
import ContentCopyIcon from '@mui/icons-material/ContentCopy'
import BugReportIcon from '@mui/icons-material/BugReport'
import { getAuthDebugLines, clearAuthDebugLines, isAuthDebugEnabled, authDebugLog } from '../utils/authDebugLog'
import { useAuth } from '../context/AuthContext'
import { useLocation } from 'react-router-dom'

/**
 * Painel flutuante para copiar logs quando não dá para copiar do console.
 * Ativar: ?debug=1 ou localStorage CONTROLTECH_DEBUG=1
 */
export function DebugAuthPanel() {
  const [open, setOpen] = useState(false)
  const [enabled, setEnabled] = useState(false)
  const [tick, setTick] = useState(0)
  const { loading, isAuthenticated, user } = useAuth()
  const location = useLocation()
  const lastPathRef = useRef('')

  useEffect(() => {
    setEnabled(isAuthDebugEnabled())
  }, [location.search])

  useEffect(() => {
    if (!enabled) return
    if (lastPathRef.current === location.pathname) return
    lastPathRef.current = location.pathname
    authDebugLog(
      `rota=${location.pathname} loading=${loading} auth=${isAuthenticated} user=${user?.email || '-'}`
    )
  }, [enabled, location.pathname, loading, isAuthenticated, user?.email])

  if (!enabled) return null

  const text = [
    `URL: ${typeof window !== 'undefined' ? window.location.href : ''}`,
    `Path: ${location.pathname}`,
    `loading=${loading} isAuthenticated=${isAuthenticated}`,
    `user=${user?.email || 'null'}`,
    '--- logs ---',
    ...getAuthDebugLines(),
  ].join('\n')

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text)
      authDebugLog('copiado para área de transferência')
      setTick((t) => t + 1)
    } catch {
      const ta = document.createElement('textarea')
      ta.value = text
      document.body.appendChild(ta)
      ta.select()
      document.execCommand('copy')
      document.body.removeChild(ta)
      authDebugLog('copiado via execCommand')
    }
  }

  return (
    <>
      <Box
        sx={{
          position: 'fixed',
          right: 8,
          bottom: 8,
          zIndex: 99999,
        }}
      >
        {!open ? (
          <Button
            variant="contained"
            color="warning"
            size="small"
            startIcon={<BugReportIcon />}
            onClick={() => setOpen(true)}
          >
            DEBUG
          </Button>
        ) : (
          <Paper
            elevation={8}
            sx={{
              p: 1,
              maxWidth: 'min(96vw, 520px)',
              maxHeight: '50vh',
              display: 'flex',
              flexDirection: 'column',
              gap: 0.5,
            }}
          >
            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <Typography variant="caption" fontWeight="bold">
                Auth debug (tick {tick})
              </Typography>
              <IconButton size="small" onClick={() => setOpen(false)} aria-label="fechar">
                <CloseIcon fontSize="small" />
              </IconButton>
            </Box>
            <Button
              size="small"
              variant="outlined"
              startIcon={<ContentCopyIcon />}
              onClick={copy}
            >
              Copiar tudo
            </Button>
            <Button size="small" onClick={() => { clearAuthDebugLines(); setTick((t) => t + 1) }}>
              Limpar logs
            </Button>
            <Box
              component="pre"
              sx={{
                m: 0,
                p: 1,
                fontSize: 10,
                overflow: 'auto',
                bgcolor: 'grey.100',
                maxHeight: 240,
                whiteSpace: 'pre-wrap',
                wordBreak: 'break-all',
              }}
            >
              {text}
            </Box>
          </Paper>
        )}
      </Box>
    </>
  )
}
