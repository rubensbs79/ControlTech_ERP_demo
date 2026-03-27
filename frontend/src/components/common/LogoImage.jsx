import React, { useState, useEffect } from 'react'
import { Box, CircularProgress } from '@mui/material'
import api from '../../services/api'

const LogoImage = ({ logomarcaPath, sx, ...props }) => {
  const [imageUrl, setImageUrl] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (!logomarcaPath) {
      setImageUrl(null)
      setLoading(false)
      return
    }

    const carregarLogomarca = async () => {
      setLoading(true)
      setError(null)

      try {
        // Construir URL correta: o path vem como /api/uploads/logos/logo_xxx.jpg
        // mas a baseURL já inclui /api, então precisamos apenas uploads/logos/logo_xxx.jpg
        let url = logomarcaPath
        
        // Remover /api/ do início se presente
        if (url.startsWith('/api/')) {
          url = url.substring(5) // Remove '/api/'
        } else if (url.startsWith('/api')) {
          url = url.substring(4) // Remove '/api'
        }
        
        // Garantir que não começa com /
        if (url.startsWith('/')) {
          url = url.substring(1)
        }

        if (import.meta.env.DEV) {
          // eslint-disable-next-line no-console
          console.debug('Logomarca:', url)
        }

        // Carregar arquivo com autenticação
        const response = await api.get(url, {
          responseType: 'blob',
        })

        if (!response.data) {
          throw new Error('Arquivo vazio ou inválido')
        }

        // Criar blob URL
        const blob = new Blob([response.data], { type: 'image/jpeg' })
        const blobUrl = URL.createObjectURL(blob)
        setImageUrl(blobUrl)
      } catch (err) {
        // 404 = arquivo ausente no servidor (deploy sem pasta uploads); não é falha de login
        const status = err.response?.status
        if (import.meta.env.DEV && status !== 404) {
          // eslint-disable-next-line no-console
          console.error('Erro ao carregar logomarca:', err)
        }
        setError(err)
        setImageUrl(null)
      } finally {
        setLoading(false)
      }
    }

    carregarLogomarca()

    // Cleanup: revogar blob URL quando desmontar
    return () => {
      if (imageUrl) {
        URL.revokeObjectURL(imageUrl)
      }
    }
  }, [logomarcaPath])

  // Limpar blob URL quando o path mudar
  useEffect(() => {
    return () => {
      if (imageUrl) {
        URL.revokeObjectURL(imageUrl)
      }
    }
  }, [imageUrl])

  if (!logomarcaPath) return null

  if (loading) {
    return (
      <Box sx={{ ...sx, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <CircularProgress size={16} />
      </Box>
    )
  }

  if (error || !imageUrl) {
    return null
  }

  return (
    <Box
      component="img"
      src={imageUrl}
      alt="Logomarca"
      sx={sx}
      {...props}
    />
  )
}

export default LogoImage

