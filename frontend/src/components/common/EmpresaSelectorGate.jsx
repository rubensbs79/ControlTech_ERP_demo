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
} from '@mui/material'
import { useAuth } from '../../context/AuthContext'
import { useSindicato } from '../../context/SindicatoContext'
import { toast } from 'react-toastify'

/**
 * Master precisa escolher empresa para operar (tenant).
 * Abre automaticamente após login quando não houver empresa selecionada.
 */
export function EmpresaSelectorGate() {
  const { isAuthenticated, loading: authLoading, isMaster } = useAuth()
  const { empresas, empresaIdSelecionada, setEmpresaIdSelecionada, carregarSindicato } = useSindicato()
  const [open, setOpen] = useState(false)
  const [selected, setSelected] = useState('')

  const shouldGate = useMemo(() => {
    if (authLoading) return false
    if (!isAuthenticated) return false
    if (!isMaster()) return false
    return !empresaIdSelecionada
  }, [authLoading, isAuthenticated, isMaster, empresaIdSelecionada])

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

  const confirmar = async () => {
    const id = Number(selected)
    if (!id) {
      toast.error('Selecione uma empresa para continuar')
      return
    }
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
      </DialogContent>
      <DialogActions>
        <Button variant="contained" onClick={confirmar}>
          Continuar
        </Button>
      </DialogActions>
    </Dialog>
  )
}

