import React, { useCallback, useEffect, useMemo, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Chip,
  Dialog,
  DialogContent,
  DialogTitle,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material'
import { Add, Edit } from '@mui/icons-material'
import { toast } from 'react-toastify'
import { usuarioService } from '../services/usuarioService'
import { formatCPF, formatPhone } from '../utils/formatters'
import { Loading } from '../components/common/Loading'
import UsuarioForm from '../components/usuarios/UsuarioForm'
import { useAuth } from '../context/AuthContext'
import { useSindicato } from '../context/SindicatoContext'
import { filtrarUsuariosClientesFinanceiros } from '../utils/clienteFinanceiro'

const FinanceiroClientes = () => {
  const { isMaster, user } = useAuth()
  const { empresaIdSelecionada } = useSindicato()
  const [loading, setLoading] = useState(true)
  const [todos, setTodos] = useState([])
  const [openForm, setOpenForm] = useState(false)
  const [editando, setEditando] = useState(null)

  const empresaContextoId = useMemo(() => {
    if (isMaster()) {
      return empresaIdSelecionada ? Number(empresaIdSelecionada) : null
    }
    return user?.empresa_id != null ? Number(user.empresa_id) : null
  }, [isMaster, user?.empresa_id, empresaIdSelecionada])

  const clientes = useMemo(
    () => filtrarUsuariosClientesFinanceiros(todos, empresaContextoId),
    [todos, empresaContextoId]
  )

  const somenteClienteNoForm = !editando || (String(editando.tipo_usuario || '').toLowerCase() === 'comum')

  const carregar = useCallback(async () => {
    if (empresaContextoId == null) {
      setTodos([])
      setLoading(false)
      return
    }
    setLoading(true)
    try {
      const data = await usuarioService.listar(0, 500, null, empresaContextoId)
      setTodos(data || [])
    } catch (e) {
      toast.error('Erro ao carregar clientes')
      setTodos([])
    } finally {
      setLoading(false)
    }
  }, [empresaContextoId])

  useEffect(() => {
    carregar()
  }, [carregar])

  const handleNovo = () => {
    setEditando(null)
    setOpenForm(true)
  }

  const handleEditar = (row) => {
    setEditando(row)
    setOpenForm(true)
  }

  const handleFecharForm = () => {
    setOpenForm(false)
    setEditando(null)
  }

  const handleSalvo = () => {
    handleFecharForm()
    carregar()
  }

  if (isMaster() && !empresaIdSelecionada) {
    return (
      <Box>
        <Typography variant="h4" sx={{ mb: 2 }}>
          Clientes (Financeiro)
        </Typography>
        <Alert severity="warning">
          Selecione uma empresa na barra superior para listar e cadastrar clientes.
        </Alert>
      </Box>
    )
  }

  if (!isMaster() && user?.empresa_id == null) {
    return (
      <Box>
        <Typography variant="h4" sx={{ mb: 2 }}>
          Clientes (Financeiro)
        </Typography>
        <Alert severity="warning">
          Seu usuário precisa estar vinculado a uma empresa para gerenciar clientes.
        </Alert>
      </Box>
    )
  }

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2, flexWrap: 'wrap', gap: 1 }}>
        <Typography variant="h4">Clientes (Financeiro)</Typography>
        <Button variant="contained" startIcon={<Add />} onClick={handleNovo}>
          Novo cliente
        </Button>
      </Box>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        <strong>Vínculo:</strong> não existe cadastro separado de &quot;cliente&quot;: a cobrança aponta para o mesmo usuário da empresa
        (comum, admin ou gerente). O perfil master não entra como devedor. <strong>Novo cliente</strong> cria usuário com perfil comum;
        para alterar admin/gerente, use <strong>Ver / editar</strong> aqui ou a tela Usuários.
      </Typography>

      <Paper>
        {loading ? (
          <Loading />
        ) : (
          <TableContainer>
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell>Nome</TableCell>
                  <TableCell>Perfil</TableCell>
                  <TableCell>CPF</TableCell>
                  <TableCell>Email</TableCell>
                  <TableCell>Telefone</TableCell>
                  <TableCell align="right">Ações</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {clientes.length === 0 && (
                  <TableRow>
                    <TableCell colSpan={6}>
                      Nenhum usuário elegível para esta empresa. Cadastre um novo cliente (perfil comum) ou verifique usuários vinculados à empresa.
                    </TableCell>
                  </TableRow>
                )}
                {clientes.map((c) => (
                  <TableRow key={c.id} hover>
                    <TableCell>{c.nome}</TableCell>
                    <TableCell>
                      <Chip size="small" label={(c.tipo_usuario || c.tipo_usuario_str || '—').toString()} />
                    </TableCell>
                    <TableCell>{formatCPF(c.cpf)}</TableCell>
                    <TableCell>{c.email}</TableCell>
                    <TableCell>{formatPhone(c.telefone)}</TableCell>
                    <TableCell align="right">
                      <Button size="small" startIcon={<Edit />} onClick={() => handleEditar(c)}>
                        Ver / editar
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        )}
      </Paper>

      <Dialog open={openForm} onClose={handleFecharForm} maxWidth="md" fullWidth>
        <DialogTitle>
          {!editando && 'Novo cliente (perfil comum)'}
          {editando &&
            (String(editando.tipo_usuario || '').toLowerCase() === 'comum'
              ? 'Editar cliente'
              : 'Editar cadastro de usuário')}
        </DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 1 }}>
            <UsuarioForm
              usuario={editando}
              onSalvar={handleSalvo}
              onCancelar={handleFecharForm}
              somenteCliente={somenteClienteNoForm}
              empresaIdClasses={empresaContextoId}
            />
          </Box>
        </DialogContent>
      </Dialog>
    </Box>
  )
}

export default FinanceiroClientes
