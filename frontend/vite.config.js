import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  /** Mesma porta que run_service.sh (FRONTEND_PORT) quando usar `vite preview` em vez de `serve`. */
  const previewPort = Number(process.env.FRONTEND_PORT || 8101)
  const disableHmr = env.VITE_DISABLE_HMR === 'true'
  const hmrHost = env.VITE_HMR_HOST?.trim()
  const hmrClientPort = env.VITE_HMR_CLIENT_PORT ? Number(env.VITE_HMR_CLIENT_PORT) : undefined
  const hmrProtocol = env.VITE_HMR_PROTOCOL === 'wss' ? 'wss' : 'ws'

  // Atrás do Nginx (domínio na porta 80/443): sem isso o HMR tenta ws na porta do Vite (8201) e falha.
  const hmr =
    disableHmr
      ? false
      : hmrHost
        ? {
            overlay: true,
            host: hmrHost,
            ...(hmrClientPort ? { clientPort: hmrClientPort } : {}),
            protocol: hmrProtocol,
          }
        : { overlay: true }

  return {
    plugins: [
      react({
        fastRefresh: {
          strict: false,
        },
      }),
    ],
    server: {
      host: '0.0.0.0',
      port: 8201,
      strictPort: true,
      allowedHosts: [
        'democontroltech.sistemasrbs.com.br',
        'gestfin.sistemasrbs.com.br',
        'sinteepap.sistemasrbs.com.br',
        '31.97.95.14',
        'localhost',
        '127.0.0.1',
        '172.16.98.8',
      ],
      proxy: {
        '/api': {
          target: 'http://127.0.0.1:8202',
          changeOrigin: true,
          secure: false,
          ws: true,
        },
      },
      hmr,
    },
    preview: {
      host: '0.0.0.0',
      port: previewPort,
      strictPort: true,
    },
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
  }
})
