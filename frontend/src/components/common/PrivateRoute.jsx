import { Navigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'

export const PrivateRoute = ({ children, requireAdmin = false, requireMaster = false, requireAdminOrMaster = false }) => {
  const { isAuthenticated, loading, isAdmin, isMaster, user } = useAuth()

  if (loading) {
    return <div>Carregando...</div>
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  if (requireMaster && !isMaster()) {
    return <Navigate to="/" replace />
  }

  if (requireAdminOrMaster) {
    const tipo = user?.tipo_usuario || user?.tipo_usuario_str || ''
    const podeAcessar = isMaster() || tipo === 'admin'
    if (!podeAcessar) {
      return <Navigate to="/" replace />
    }
  }

  if (requireAdmin) {
    // Verificar se é master, admin ou gerente
    const tipo = user?.tipo_usuario || user?.tipo_usuario_str || ''
    const podeAcessar = isMaster() || tipo === 'admin' || tipo === 'gerente'
    if (!podeAcessar) {
      return <Navigate to="/" replace />
    }
  }

  return children
}
