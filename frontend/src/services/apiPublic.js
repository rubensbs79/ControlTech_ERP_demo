import axios from 'axios'
import { API_URL } from '../utils/constants'

// Instância do axios para APIs públicas (sem autenticação)
const apiPublic = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Interceptor para tratar erros (sem redirecionamento de login)
apiPublic.interceptors.response.use(
  (response) => response,
  (error) => {
    // Não fazer nada especial, apenas retornar o erro
    return Promise.reject(error)
  }
)

export default apiPublic

