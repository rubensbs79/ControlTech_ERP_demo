import React from 'react'
import { Container, Paper, Typography, Box } from '@mui/material'
import RecuperarSenhaForm from '../components/auth/RecuperarSenhaForm'

const RecuperarSenha = () => {
  return (
    <Container maxWidth="sm">
      <Box
        sx={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          minHeight: '100vh',
        }}
      >
        <Paper elevation={3} sx={{ p: 4, width: '100%' }}>
          <Typography variant="h4" component="h1" gutterBottom align="center">
            Recuperar Senha
          </Typography>
          <RecuperarSenhaForm onClose={() => window.location.href = '/login'} />
        </Paper>
      </Box>
    </Container>
  )
}

export default RecuperarSenha

