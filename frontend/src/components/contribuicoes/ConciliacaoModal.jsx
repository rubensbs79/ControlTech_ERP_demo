import React, { useState } from 'react'
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  RadioGroup,
  FormControlLabel,
  Radio,
  FormControl,
  FormLabel,
  Box,
} from '@mui/material'
import { contribuicaoService } from '../../services/contribuicaoService'
import { toast } from 'react-toastify'

const ConciliacaoModal = ({ open, contribuicao, onClose, onSalvar }) => {
  const [status, setStatus] = useState('aprovado')
  const [observacoes, setObservacoes] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSalvar = async () => {
    if (status === 'reprovado' && !observacoes.trim()) {
      toast.error('Observações são obrigatórias ao reprovar')
      return
    }

    setLoading(true)
    try {
      await contribuicaoService.conciliar(
        contribuicao.id,
        status,
        observacoes || null
      )
      toast.success('Contribuição conciliada com sucesso')
      onSalvar()
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erro ao conciliar contribuição')
    } finally {
      setLoading(false)
    }
  }

  if (!contribuicao) return null

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>Conciliar Contribuição</DialogTitle>
      <DialogContent>
        <Box sx={{ mt: 2 }}>
          <FormControl component="fieldset">
            <FormLabel component="legend">Status</FormLabel>
            <RadioGroup
              value={status}
              onChange={(e) => setStatus(e.target.value)}
            >
              <FormControlLabel
                value="aprovado"
                control={<Radio />}
                label="Aprovar"
              />
              <FormControlLabel
                value="reprovado"
                control={<Radio />}
                label="Reprovar"
              />
            </RadioGroup>
          </FormControl>
          <TextField
            fullWidth
            label="Observações"
            multiline
            rows={4}
            value={observacoes}
            onChange={(e) => setObservacoes(e.target.value)}
            required={status === 'reprovado'}
            helperText={
              status === 'reprovado'
                ? 'Observações são obrigatórias ao reprovar'
                : ''
            }
            sx={{ mt: 2 }}
          />
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancelar</Button>
        <Button
          variant="contained"
          onClick={handleSalvar}
          disabled={loading}
        >
          {loading ? 'Salvando...' : 'Salvar'}
        </Button>
      </DialogActions>
    </Dialog>
  )
}

export default ConciliacaoModal






