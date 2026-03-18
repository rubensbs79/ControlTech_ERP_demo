import React, { useState, useEffect } from 'react'
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Box,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Checkbox,
  Button,
  Paper,
  Chip,
} from '@mui/material'
import { permissaoService } from '../../services/permissaoService'
import { recursoService } from '../../services/recursoService'
import { toast } from 'react-toastify'

const GerenciarPermissoes = ({ tipoUsuario, open, onClose, onSave }) => {
  const [recursos, setRecursos] = useState([])
  const [permissoes, setPermissoes] = useState({})
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (open && tipoUsuario) {
      carregarDados()
    }
  }, [open, tipoUsuario])

  const carregarDados = async () => {
    setLoading(true)
    try {
      const [recursosData, permissoesData] = await Promise.all([
        recursoService.listar(),
        permissaoService.listar(tipoUsuario.id, null)
      ])

      setRecursos(recursosData)

      // Inicializar permissões para todos os recursos
      const permissoesObj = {}
      recursosData.forEach(recurso => {
        const permExistente = permissoesData.find(p => p.recurso_id === recurso.id)
        if (permExistente) {
          permissoesObj[recurso.id] = {
            id: permExistente.id,
            pode_visualizar: permExistente.pode_visualizar,
            pode_criar: permExistente.pode_criar,
            pode_editar: permExistente.pode_editar,
            pode_excluir: permExistente.pode_excluir,
          }
        } else {
          permissoesObj[recurso.id] = {
            pode_visualizar: false,
            pode_criar: false,
            pode_editar: false,
            pode_excluir: false,
          }
        }
      })

      setPermissoes(permissoesObj)
    } catch (error) {
      console.error('Erro ao carregar permissões:', error)
      toast.error('Erro ao carregar permissões')
    } finally {
      setLoading(false)
    }
  }

  const handleTogglePermissao = (recursoId, campo) => {
    setPermissoes(prev => {
      const newPerms = { ...prev }
      if (!newPerms[recursoId]) {
        newPerms[recursoId] = {
          pode_visualizar: false,
          pode_criar: false,
          pode_editar: false,
          pode_excluir: false,
        }
      }
      newPerms[recursoId][campo] = !newPerms[recursoId][campo]

      // Se desmarcar visualizar, desmarcar as outras também
      if (campo === 'pode_visualizar' && !newPerms[recursoId][campo]) {
        newPerms[recursoId].pode_criar = false
        newPerms[recursoId].pode_editar = false
        newPerms[recursoId].pode_excluir = false
      }

      return newPerms
    })
  }

  const handleSalvar = async () => {
    try {
      // Salvar permissões individualmente para cada recurso
      const promessas = []
      
      for (const recursoId of Object.keys(permissoes).map(Number)) {
        const perm = permissoes[recursoId]
        
        // Verificar se houve mudança (se já existe ou se tem alguma permissão marcada)
        const temAlgumaPermissao = perm.pode_visualizar || perm.pode_criar || perm.pode_editar || perm.pode_excluir
        
        if (perm.id) {
          // Sempre atualizar se já existe
          promessas.push(
            permissaoService.atualizar(perm.id, {
              pode_visualizar: perm.pode_visualizar,
              pode_criar: perm.pode_criar,
              pode_editar: perm.pode_editar,
              pode_excluir: perm.pode_excluir,
            })
          )
        } else if (temAlgumaPermissao) {
          // Criar nova apenas se tiver alguma permissão marcada
          promessas.push(
            permissaoService.criar({
              tipo_usuario_id: tipoUsuario.id,
              recurso_id: recursoId,
              pode_visualizar: perm.pode_visualizar,
              pode_criar: perm.pode_criar,
              pode_editar: perm.pode_editar,
              pode_excluir: perm.pode_excluir,
            })
          )
        }
      }

      await Promise.all(promessas)

      toast.success('Permissões salvas com sucesso!')
      if (onSave) onSave()
      onClose()
    } catch (error) {
      console.error('Erro ao salvar permissões:', error)
      toast.error(error.response?.data?.detail || 'Erro ao salvar permissões')
    }
  }

  if (!tipoUsuario) return null

  return (
    <Dialog open={open} onClose={onClose} maxWidth="md" fullWidth>
      <DialogTitle>
        Gerenciar Permissões - {tipoUsuario.nome}
      </DialogTitle>
      <DialogContent>
        <Box sx={{ pt: 2 }}>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            {tipoUsuario.descricao || 'Configure as permissões para este tipo de usuário'}
          </Typography>

          {loading ? (
            <Typography>Carregando...</Typography>
          ) : (
            <TableContainer component={Paper} variant="outlined">
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>Recurso</TableCell>
                    <TableCell align="center">Visualizar</TableCell>
                    <TableCell align="center">Criar</TableCell>
                    <TableCell align="center">Editar</TableCell>
                    <TableCell align="center">Excluir</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {recursos.map((recurso) => {
                    const perm = permissoes[recurso.id] || {
                      pode_visualizar: false,
                      pode_criar: false,
                      pode_editar: false,
                      pode_excluir: false,
                    }

                    return (
                      <TableRow key={recurso.id}>
                        <TableCell>
                          <Typography variant="body2" fontWeight="medium">
                            {recurso.nome}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {recurso.codigo}
                          </Typography>
                        </TableCell>
                        <TableCell align="center">
                          <Checkbox
                            checked={perm.pode_visualizar}
                            onChange={() => handleTogglePermissao(recurso.id, 'pode_visualizar')}
                          />
                        </TableCell>
                        <TableCell align="center">
                          <Checkbox
                            checked={perm.pode_criar}
                            disabled={!perm.pode_visualizar}
                            onChange={() => handleTogglePermissao(recurso.id, 'pode_criar')}
                          />
                        </TableCell>
                        <TableCell align="center">
                          <Checkbox
                            checked={perm.pode_editar}
                            disabled={!perm.pode_visualizar}
                            onChange={() => handleTogglePermissao(recurso.id, 'pode_editar')}
                          />
                        </TableCell>
                        <TableCell align="center">
                          <Checkbox
                            checked={perm.pode_excluir}
                            disabled={!perm.pode_visualizar}
                            onChange={() => handleTogglePermissao(recurso.id, 'pode_excluir')}
                          />
                        </TableCell>
                      </TableRow>
                    )
                  })}
                </TableBody>
              </Table>
            </TableContainer>
          )}
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancelar</Button>
        <Button variant="contained" onClick={handleSalvar} disabled={loading}>
          Salvar Permissões
        </Button>
      </DialogActions>
    </Dialog>
  )
}

export default GerenciarPermissoes

