import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const FRONTEND_PORT = Number(process.env.FRONTEND_PORT || 8101)
const BACKEND_PORT = Number(process.env.BACKEND_PORT || 8102)
const APP_DOMAINS = (process.env.APP_DOMAINS ||
  'gestfin.sistemasrbs.com.br,sinteepap.sistemasrbs.com.br,democontroltech.sistemasrbs.com.br,31.97.95.14,localhost,127.0.0.1,172.16.98.8')
  .split(',')
  .map((h) => h.trim())
  .filter(Boolean)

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
    port: FRONTEND_PORT,
    allowedHosts: APP_DOMAINS,
    proxy: {
      '/api': {
        target: `http://127.0.0.1:${BACKEND_PORT}`,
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
