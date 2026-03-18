import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [
    react({
      // Configurar Fast Refresh para evitar problemas com DOM
      fastRefresh: {
        strict: false, // Desabilitar strict mode no Fast Refresh
      },
    })
  ],
  server: {
    host: '0.0.0.0',
    port: 8001,
    allowedHosts: [
      'gestfin.sistemasrbs.com.br',
      'sinteepap.sistemasrbs.com.br',
      'cloud.traxxtecnologia.com.br',
      '31.97.95.14',
      'localhost',
      '127.0.0.1',
      '172.16.98.8'
    ],
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8002',
        changeOrigin: true,
        secure: false,
        ws: true,
      },
    },
    // Configurações para evitar problemas com HMR
    hmr: {
      overlay: true,
    },
  },
  // Otimizações de build
  build: {
    sourcemap: false,
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom', 'react-router-dom'],
          mui: ['@mui/material', '@mui/icons-material'],
        },
      },
    },
  },
})
