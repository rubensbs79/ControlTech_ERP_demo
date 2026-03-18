import React, { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Box, CircularProgress, Typography } from '@mui/material'
import apiPublic from '../services/apiPublic'

const RedirectLinkCurto = () => {
  const { codigo } = useParams()
  const navigate = useNavigate()
  const [erro, setErro] = useState(null)

  useEffect(() => {
    const executar = async () => {
      if (!codigo) {
        navigate('/login', { replace: true })
        return
      }

      try {
        // Resolver código curto em slug/token via API
        const resp = await apiPublic.get(`/publico/resolver/${codigo}`)
        const { slug, token } = resp.data || {}

        if (slug && token) {
          navigate(`/contribuir/${slug}/${token}`, { replace: true })
          return
        }

        setErro('Link curto inválido')
        setTimeout(() => navigate('/login', { replace: true }), 2000)
      } catch (error) {
        console.error('Erro ao resolver link curto:', error)
        if (error.response?.status === 404) {
          setErro('Link curto não encontrado')
        } else if (error.response?.status === 410) {
          setErro('Campanha encerrada')
        } else {
          setErro('Erro ao processar link curto')
        }
        setTimeout(() => navigate('/login', { replace: true }), 2000)
      }
    }

    executar()
  }, [codigo, navigate])

  return (
    <Box
      sx={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '100vh',
        gap: 2,
      }}
    >
      <CircularProgress />
      <Typography variant="body1">
        {erro || 'Redirecionando...'}
      </Typography>
    </Box>
  )
}

export default RedirectLinkCurto
