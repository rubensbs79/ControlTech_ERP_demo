import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Dev Vite: demo 8101/8102; em pasta de produção use FRONTEND_PORT no .env (ex.: 8001)
const FRONTEND_PORT = Number(process.env.FRONTEND_PORT || 8101)
const BACKEND_PORT = Number(process.env.BACKEND_PORT || 8102)
// Domínios para allowedHosts: defina APP_DOMAINS no .runtime.env (não fixar domínios de terceiros no repositório)
const APP_DOMAINS = (process.env.APP_DOMAINS || 'localhost,127.0.0.1')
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
