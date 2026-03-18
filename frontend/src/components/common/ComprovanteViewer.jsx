import React, { useState, useEffect } from 'react'
import {
  Dialog,
  DialogTitle,
  DialogContent,
  IconButton,
  Box,
  CircularProgress,
} from '@mui/material'
import { Close } from '@mui/icons-material'
import api from '../../services/api'

const ComprovanteViewer = ({ open, onClose, comprovantePath, comprovanteNome }) => {
  const [fileUrl, setFileUrl] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (!open || !comprovantePath) {
      setFileUrl(null)
      setError(null)
      return
    }

    const carregarArquivo = async () => {
      setLoading(true)
      setError(null)

      try {
        // Extrair nome do arquivo do path (pode vir em vários formatos)
        let filename = comprovantePath
        
        // Se contém /uploads/ ou /api/uploads/, extrair apenas o nome do arquivo
        if (filename.includes('/')) {
          // Pegar apenas o nome do arquivo (última parte do path)
          filename = filename.split('/').pop()
        }
        
        // Remover espaços e caracteres especiais
        filename = filename.trim()
        
        // Construir URL correta para o endpoint
        // O baseURL já inclui /api, então usamos apenas uploads/
        const url = `uploads/${filename}`

        console.log('Carregando arquivo:', url)
        console.log('Path original:', comprovantePath)
        console.log('Filename extraído:', filename)

        // Fazer fetch do arquivo com autenticação
        const response = await api.get(url, {
          responseType: 'blob',
        })

        // Verificar se a resposta é válida
        if (!response.data) {
          throw new Error('Arquivo vazio ou inválido')
        }

        // Determinar o tipo MIME baseado na extensão
        const extension = filename.toLowerCase().split('.').pop()
        let mimeType = 'application/octet-stream'
        if (extension === 'pdf') {
          mimeType = 'application/pdf'
        } else if (['jpg', 'jpeg'].includes(extension)) {
          mimeType = 'image/jpeg'
        }

        // Criar blob URL com o tipo MIME correto
        const blob = new Blob([response.data], { type: mimeType })
        const blobUrl = URL.createObjectURL(blob)
        setFileUrl(blobUrl)
      } catch (err) {
        console.error('Erro ao carregar arquivo:', err)
        console.error('Path tentado:', comprovantePath)
        setError(`Erro ao carregar o arquivo: ${err.response?.data?.detail || err.message || 'Erro desconhecido'}`)
      } finally {
        setLoading(false)
      }
    }

    carregarArquivo()

    // Cleanup: revogar blob URL quando o componente desmontar ou o dialog fechar
    return () => {
      if (fileUrl) {
        URL.revokeObjectURL(fileUrl)
      }
    }
  }, [open, comprovantePath])

  // Limpar blob URL quando o dialog fechar
  useEffect(() => {
    if (!open && fileUrl) {
      URL.revokeObjectURL(fileUrl)
      setFileUrl(null)
    }
  }, [open, fileUrl])

  if (!comprovantePath) return null

  const isPDF = comprovantePath.toLowerCase().endsWith('.pdf')

  return (
    <Dialog
      open={open}
      onClose={onClose}
      maxWidth="lg"
      fullWidth
      PaperProps={{
        sx: {
          height: '90vh',
        },
      }}
    >
      <DialogTitle>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span>Comprovante: {comprovanteNome || 'Visualizar'}</span>
          <IconButton onClick={onClose} size="small">
            <Close />
          </IconButton>
        </Box>
      </DialogTitle>
      <DialogContent dividers sx={{ p: 0, height: '100%', overflow: 'hidden' }}>
        <Box sx={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          {loading ? (
            <CircularProgress />
          ) : error ? (
            <Box sx={{ p: 3, textAlign: 'center' }}>
              <p style={{ color: 'error.main' }}>{error}</p>
            </Box>
          ) : fileUrl ? (
            isPDF ? (
              <iframe
                src={fileUrl}
                style={{
                  width: '100%',
                  height: '100%',
                  border: 'none',
                }}
                title="Visualizar PDF"
              />
            ) : (
              <img
                src={fileUrl}
                alt="Comprovante"
                style={{
                  maxWidth: '100%',
                  maxHeight: '100%',
                  objectFit: 'contain',
                }}
              />
            )
          ) : null}
        </Box>
      </DialogContent>
    </Dialog>
  )
}

export default ComprovanteViewer
