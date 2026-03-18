import React from 'react'
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Box,
  Typography,
  Divider,
  IconButton,
} from '@mui/material'
import { Close, Email, Phone } from '@mui/icons-material'
import LogoImage from './LogoImage'
import { useSindicato } from '../../context/SindicatoContext'

const InfoSistemaDialog = ({ open, onClose }) => {
  const { nomeSistema, logomarcaPath, sindicato } = useSindicato()
  
  const nomeDesenvolvedor = sindicato?.nome_desenvolvedor || ''
  const emailContato = sindicato?.email_contato || ''
  const telefoneContato = sindicato?.telefone_contato || ''
  
  // Função para formatar número de telefone para link do WhatsApp
  const formatarTelefoneWhatsApp = (telefone) => {
    if (!telefone) return ''
    
    // Remove todos os caracteres não numéricos
    let numerosApenas = telefone.replace(/\D/g, '')
    
    // Se o número não começar com código do país (55 para Brasil), adiciona
    if (numerosApenas.length >= 10 && numerosApenas.length <= 11 && !numerosApenas.startsWith('55')) {
      numerosApenas = `55${numerosApenas}`
    }
    
    return numerosApenas
  }
  
  // Gerar link do WhatsApp
  const whatsappLink = telefoneContato 
    ? `https://wa.me/${formatarTelefoneWhatsApp(telefoneContato)}`
    : ''

  return (
    <Dialog
      open={open}
      onClose={onClose}
      maxWidth="sm"
      fullWidth
      PaperProps={{
        sx: {
          borderRadius: 2,
        },
      }}
    >
      <DialogTitle>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Typography variant="h6">Informações do Sistema</Typography>
          <IconButton onClick={onClose} size="small">
            <Close />
          </IconButton>
        </Box>
      </DialogTitle>
      
      <DialogContent>
        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2, py: 2 }}>
          {/* Logomarca 5x5cm */}
          {logomarcaPath && (
            <Box
              sx={{
                width: '5cm',
                height: '5cm',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                border: '1px solid #e0e0e0',
                borderRadius: 2,
                p: 1,
                backgroundColor: '#fafafa',
              }}
            >
              <LogoImage
                logomarcaPath={logomarcaPath}
                sx={{
                  maxWidth: '100%',
                  maxHeight: '100%',
                  width: 'auto',
                  height: 'auto',
                  objectFit: 'contain',
                }}
              />
            </Box>
          )}
          
          <Divider sx={{ width: '100%' }} />
          
          {/* Nome do Sistema */}
          {nomeSistema && (
            <Box sx={{ textAlign: 'center', width: '100%' }}>
              <Typography variant="h5" sx={{ fontWeight: 600, color: 'primary.main' }}>
                {nomeSistema}
              </Typography>
            </Box>
          )}
          
          <Divider sx={{ width: '100%' }} />
          
          {/* Informações de Contato */}
          <Box sx={{ width: '100%', display: 'flex', flexDirection: 'column', gap: 2 }}>
            {nomeDesenvolvedor && (
              <Box>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>
                  Desenvolvedor
                </Typography>
                <Typography variant="body1" sx={{ fontWeight: 500 }}>
                  {nomeDesenvolvedor}
                </Typography>
              </Box>
            )}
            
            {emailContato && (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Email color="action" />
                <Box>
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>
                    Email de Contato
                  </Typography>
                  <Typography variant="body1" component="a" href={`mailto:${emailContato}`} sx={{ color: 'primary.main', textDecoration: 'none' }}>
                    {emailContato}
                  </Typography>
                </Box>
              </Box>
            )}
            
            {telefoneContato && (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Phone color="action" />
                <Box>
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>
                    Telefone de Contato
                  </Typography>
                  <Typography 
                    variant="body1" 
                    component="a" 
                    href={whatsappLink}
                    target="_blank"
                    rel="noopener noreferrer"
                    sx={{ 
                      color: 'primary.main', 
                      textDecoration: 'none',
                      '&:hover': {
                        textDecoration: 'underline',
                      }
                    }}
                  >
                    {telefoneContato}
                  </Typography>
                </Box>
              </Box>
            )}
            
            {!nomeDesenvolvedor && !emailContato && !telefoneContato && (
              <Typography variant="body2" color="text.secondary" sx={{ fontStyle: 'italic', textAlign: 'center' }}>
                Informações de contato não configuradas
              </Typography>
            )}
          </Box>
        </Box>
      </DialogContent>
      
      <DialogActions sx={{ px: 3, pb: 2 }}>
        <Button onClick={onClose} variant="contained" fullWidth>
          Fechar
        </Button>
      </DialogActions>
    </Dialog>
  )
}

export default InfoSistemaDialog

