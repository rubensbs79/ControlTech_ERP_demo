/**
 * Vínculo no sistema: contas a receber usam `cliente_usuario_id` → `usuarios.id`.
 * Não existe tabela "clientes" separada: todo usuário da empresa pode figurar como
 * devedor/credor na cobrança, exceto o perfil master (operação global do sistema).
 */

/**
 * @param {object} usuario - registro retornado pela API de usuários
 * @param {number|null|undefined} empresaContextoId - empresa selecionada / do usuário logado
 */
export function usuarioPodeSerClienteFinanceiro(usuario, empresaContextoId) {
  if (!usuario || empresaContextoId == null) return false
  if (Number(usuario.empresa_id) !== Number(empresaContextoId)) return false
  const t = (usuario.tipo_usuario || usuario.tipo_usuario_str || '').toLowerCase()
  if (t === 'master') return false
  if (usuario.is_master === true) return false
  return true
}

export function filtrarUsuariosClientesFinanceiros(usuarios, empresaContextoId) {
  return (usuarios || []).filter((u) => usuarioPodeSerClienteFinanceiro(u, empresaContextoId))
}
