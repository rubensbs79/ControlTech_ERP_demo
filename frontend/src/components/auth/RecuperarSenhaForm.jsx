import React, { useState } from 'react'
import {
  TextField,
  Button,
  Box,
  Alert,
  Typography,
} from '@mui/material'
import { authService } from '../../services/authService'
import { toast } from 'react-toastify'
import { useSearchParams, useNavigate } from 'react-router-dom'

const RecuperarSenhaForm = ({ onClose }) => {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const token = searchParams.get('token')
  
  const [email, setEmail] = useState('')
  const [novaSenha, setNovaSenha] = useState('')
  const [confirmarSenha, setConfirmarSenha] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)

  // Se tem token, está na etapa de redefinir senha
  const isRedefinir = !!token

  const handleSolicitarRecuperacao = async (e) => {
    e.preventDefault()
    setError('')
    
    if (!email) {
      setError('Por favor, informe seu email')
      return
    }

    setLoading(true)

    try {
      await authService.recuperarSenha(email)
      toast.success('Se o email existir, você receberá um link de recuperação')
      setSuccess(true)
      setTimeout(() => {
        if (onClose) onClose()
        setSuccess(false)
        setEmail('')
      }, 2000)
    } catch (err) {
      const errorMessage = err.response?.data?.detail || 'Erro ao solicitar recuperação'
      setError(errorMessage)
      toast.error(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  const handleRedefinirSenha = async (e) => {
    e.preventDefault()
    setError('')

    if (!novaSenha) {
      setError('Por favor, informe a nova senha')
      return
    }

    if (novaSenha.length < 8) {
      setError('A senha deve ter no mínimo 8 caracteres')
      return
    }

    if (novaSenha !== confirmarSenha) {
      setError('As senhas não coincidem')
      return
    }

    setLoading(true)

    try {
      await authService.redefinirSenha(token, novaSenha)
      toast.success('Senha redefinida com sucesso!')
      setTimeout(() => {
        navigate('/login')
      }, 1500)
    } catch (err) {
      const errorMessage = err.response?.data?.detail || 'Erro ao redefinir senha'
      setError(errorMessage)
      toast.error(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  if (isRedefinir) {
    return (
      <Box component="form" onSubmit={handleRedefinirSenha} sx={{ pt: 2 }}>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          Informe sua nova senha abaixo.
        </Typography>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        <TextField
          fullWidth
          label="Nova Senha"
          type="password"
          value={novaSenha}
          onChange={(e) => setNovaSenha(e.target.value)}
          margin="normal"
          required
          autoFocus
          helperText="Mínimo de 8 caracteres"
        />

        <TextField
          fullWidth
          label="Confirmar Nova Senha"
          type="password"
          value={confirmarSenha}
          onChange={(e) => setConfirmarSenha(e.target.value)}
          margin="normal"
          required
        />

        <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2, mt: 3 }}>
          <Button onClick={() => navigate('/login')} disabled={loading}>
            Cancelar
          </Button>
          <Button type="submit" variant="contained" disabled={loading}>
            {loading ? 'Redefinindo...' : 'Redefinir Senha'}
          </Button>
        </Box>
      </Box>
    )
  }

  return (
    <Box component="form" onSubmit={handleSolicitarRecuperacao} sx={{ pt: 2 }}>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        Informe seu email e você receberá um link para redefinir sua senha.
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      {success && (
        <Alert severity="success" sx={{ mb: 2 }}>
          Email enviado com sucesso! Verifique sua caixa de entrada.
        </Alert>
      )}

      <TextField
        fullWidth
        label="Email"
        type="email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        margin="normal"
        required
        autoFocus
      />

      <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2, mt: 3 }}>
        {onClose && (
          <Button onClick={onClose} disabled={loading}>
            Cancelar
          </Button>
        )}
        <Button type="submit" variant="contained" disabled={loading || success}>
          {loading ? 'Enviando...' : 'Enviar'}
        </Button>
      </Box>
    </Box>
  )
}

export default RecuperarSenhaForm






