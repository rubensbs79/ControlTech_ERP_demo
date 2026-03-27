import React, { useEffect, useMemo, useState } from 'react'
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Typography,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Box,
  CircularProgress,
  Alert,
} from '@mui/material'
import { useAuth } from '../../context/AuthContext'
import { useSindicato } from '../../context/SindicatoContext'
import { toast } from 'react-toastify'
import { SELECAO_EMPRESA_OBRIGATORIA_KEY } from '../../utils/constants'

/**
 * Master precisa escolher empresa para operar (tenant).
 * Abre se não houver empresa ou, após login, enquanto SELECAO_EMPRESA_OBRIGATORIA_KEY estiver ativa.
 */
export function EmpresaSelectorGate() {
  const { isAuthenticated, loading: authLoading, isMaster } = useAuth()
  const {
    empresas,
    empresaIdSelecionada,
    setEmpresaIdSelecionada,
    carregarSindicato,
    loadingEmpresas,
  } = useSindicato()
  const [open, setOpen] = useState(false)
  const [selected, setSelected] = useState('')
  const [exigeSelecaoAposLogin, setExigeSelecaoAposLogin] = useState(false)

  useEffect(() => {
    if (authLoading || !isAuthenticated) return
    try {
      setExigeSelecaoAposLogin(sessionStorage.getItem(SELECAO_EMPRESA_OBRIGATORIA_KEY) === '1')
    } catch {
      setExigeSelecaoAposLogin(false)
    }
  }, [authLoading, isAuthenticated])

  const shouldGate = useMemo(() => {
    if (authLoading) return false
    if (!isAuthenticated) return false
    if (!isMaster()) return false
    if (exigeSelecaoAposLogin) return true
    return !empresaIdSelecionada
  }, [authLoading, isAuthenticated, isMaster, empresaIdSelecionada, exigeSelecaoAposLogin])

  useEffect(() => {
    if (!shouldGate) {
      setOpen(false)
      return
    }
    setOpen(true)
  }, [shouldGate])

  useEffect(() => {
    if (empresaIdSelecionada) {
      setSelected(String(empresaIdSelecionada))
    }
  }, [empresaIdSelecionada])

  useEffect(() => {
    if (!open) return
    // Se houver 1 empresa só, já vem auto-selecionada no contexto; se ainda assim abriu, selecionar localmente.
    if (!selected && empresas?.length === 1) {
      setSelected(String(empresas[0].id))
    }
  }, [open, empresas, selected])

  // Uma única empresa no sistema: após login master, confirma automaticamente (instalação típica).
  useEffect(() => {
    if (!open || !exigeSelecaoAposLogin) return
    if (loadingEmpresas || empresas.length !== 1) return
    const id = empresas[0].id
    let cancelled = false
    ;(async () => {
      try {
        sessionStorage.removeItem(SELECAO_EMPRESA_OBRIGATORIA_KEY)
      } catch {
        /* ignore */
      }
      if (cancelled) return
      setExigeSelecaoAposLogin(false)
      setEmpresaIdSelecionada(id)
      try {
        await carregarSindicato(id)
      } catch {
        /* ignore */
      }
      window.dispatchEvent(new CustomEvent('empresaSelecionadaChanged', { detail: { empresaId: id } }))
      setOpen(false)
    })()
    return () => {
      cancelled = true
    }
  }, [
    open,
    exigeSelecaoAposLogin,
    loadingEmpresas,
    empresas,
    setEmpresaIdSelecionada,
    carregarSindicato,
  ])

  const confirmar = async () => {
    const id = Number(selected)
    if (!id) {
      toast.error('Selecione uma empresa para continuar')
      return
    }
    try {
      sessionStorage.removeItem(SELECAO_EMPRESA_OBRIGATORIA_KEY)
    } catch {
      /* ignore */
    }
    setExigeSelecaoAposLogin(false)
    setEmpresaIdSelecionada(id)
    try {
      await carregarSindicato(id)
    } catch {
      // manter seleção mesmo se falhar carregar sindicato
    }
    window.dispatchEvent(new CustomEvent('empresaSelecionadaChanged', { detail: { empresaId: id } }))
    setOpen(false)
  }

  if (!isAuthenticated) return null

  return (
    <Dialog open={open} disableEscapeKeyDown fullWidth maxWidth="sm">
      <DialogTitle>Selecione a empresa</DialogTitle>
      <DialogContent>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          Você está logado como <strong>master</strong>. Para acessar relatórios e financeiro, selecione a empresa
          (tenant) que deseja operar.
        </Typography>
        {loadingEmpresas && (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 3 }}>
            <CircularProgress />
          </Box>
        )}
        {!loadingEmpresas && empresas.length === 0 && (
          <Alert severity="warning">
            Nenhuma empresa retornada pela API (ou falta de permissão). Confirme se o usuário é{' '}
            <strong>master</strong> e se o endpoint <code>/api/sindicato/listar</code> responde sem erro.
          </Alert>
        )}
        {!loadingEmpresas && empresas.length > 0 && (
          <Box>
            <FormControl fullWidth>
              <InputLabel>Empresa</InputLabel>
              <Select
                label="Empresa"
                value={selected}
                onChange={(e) => setSelected(e.target.value)}
              >
                {(empresas || []).map((e) => (
                  <MenuItem key={e.id} value={String(e.id)}>
                    {e.nome_fantasia || `Empresa #${e.id}`}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Box>
        )}
      </DialogContent>
      <DialogActions>
        <Button
          variant="contained"
          onClick={confirmar}
          disabled={loadingEmpresas || empresas.length === 0}
        >
          Continuar
        </Button>
      </DialogActions>
    </Dialog>
  )
}

