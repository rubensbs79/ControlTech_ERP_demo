import React from 'react'
import { Paper, Typography } from '@mui/material'

const MetricCard = ({ 
  title, 
  value, 
  color = 'primary',
  gradient = true,
  className = '',
  delay = 0,
  textColor = null
}) => {
  const getColorStyles = () => {
    switch (color) {
      case 'success':
        return {
          gradient: 'linear-gradient(135deg, #4CAF50 0%, #388E3C 100%)',
          solid: '#4CAF50'
        }
      case 'error':
        return {
          gradient: 'linear-gradient(135deg, #F44336 0%, #D32F2F 100%)',
          solid: '#F44336'
        }
      case 'warning':
        return {
          gradient: 'linear-gradient(135deg, #FF9800 0%, #F57C00 100%)',
          solid: '#FF9800'
        }
      case 'info':
        return {
          gradient: 'linear-gradient(135deg, #2196F3 0%, #1976D2 100%)',
          solid: '#2196F3'
        }
      default:
        return {
          gradient: 'linear-gradient(135deg, #1976D2 0%, #764BA2 100%)',
          solid: '#1976D2'
        }
    }
  }

  const colors = getColorStyles()

  return (
    <Paper
      className={`metric-card fade-in ${className}`}
      sx={{
        p: 3,
        textAlign: 'center',
        position: 'relative',
        overflow: 'hidden',
        background: 'linear-gradient(145deg, rgba(255, 255, 255, 0.95) 0%, rgba(248, 250, 252, 0.95) 100%)',
        backdropFilter: 'blur(10px)',
        WebkitBackdropFilter: 'blur(10px)',
        border: '1px solid rgba(255, 255, 255, 0.2)',
        transition: 'all 250ms ease',
        animationDelay: `${delay}ms`,
        '&::before': {
          content: '""',
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: '4px',
          background: colors.gradient,
        },
        '&:hover': {
          transform: 'translateY(-4px)',
          boxShadow: '0 20px 25px rgba(0, 0, 0, 0.15)',
        }
      }}
    >
      <Typography 
        variant="body2" 
        sx={{ 
          color: 'text.secondary', 
          mb: 1, 
          fontWeight: 500, 
          textTransform: 'uppercase', 
          letterSpacing: '0.05em',
          fontSize: '0.75rem'
        }}
      >
        {title}
      </Typography>
      <Typography
        variant="h4"
        sx={{
          background: textColor ? 'unset' : (gradient ? colors.gradient : colors.solid),
          backgroundClip: textColor ? 'unset' : (gradient ? 'text' : 'unset'),
          WebkitBackgroundClip: textColor ? 'unset' : (gradient ? 'text' : 'unset'),
          WebkitTextFillColor: textColor ? 'unset' : (gradient ? 'transparent' : 'unset'),
          color: textColor || (gradient ? 'unset' : colors.solid),
          fontWeight: 700,
          lineHeight: 1,
        }}
      >
        {value}
      </Typography>
    </Paper>
  )
}

export default MetricCard

