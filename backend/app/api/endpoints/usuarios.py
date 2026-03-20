from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import or_, text
from app.core.database import get_db
from app.core.security import get_password_hash
from app.schemas.usuario import UsuarioCreate, UsuarioUpdate, UsuarioResponse, UsuarioSenhaUpdate
from app.api.deps import get_current_user, get_current_active_admin
from app.models.usuario import Usuario
from app.models.classe import Classe
from app.services.email_service import enviar_email_aprovacao_cadastro, enviar_email_recuperacao_senha, enviar_email
from app.services.log_service import criar_log_exclusao_usuario
from datetime import datetime, timedelta
import secrets

router = APIRouter()


def _is_master_user(user: Usuario) -> bool:
    t = (getattr(user, "tipo_usuario_str", None) or getattr(user, "tipo_usuario", "") or "").lower()
    return bool(getattr(user, "is_master", False)) or t == "master"


def _table_exists(db: Session, table_name: str) -> bool:
    """Verifica se uma tabela existe no banco de dados"""
    try:
        result = db.execute(text(f"SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = '{table_name}'"))
        return result.scalar() > 0
    except Exception:
        return False


def _query_usuarios_com_classe(db: Session):
    """Cria query de usuários com classe e empresa"""
    query = db.query(Usuario)
    if _table_exists(db, 'classes'):
        try:
            query = query.options(selectinload(Usuario.classe))
        except Exception:
            pass
    # Sempre tentar carregar empresa (relacionamento existe no modelo)
    try:
        query = query.options(selectinload(Usuario.empresa))
    except Exception:
        pass
    return query


@router.get("", response_model=List[UsuarioResponse])
def listar_usuarios(
    skip: int = Query(0, ge=0),
    # Limite máximo elevado para telas que listam toda a empresa (ex.: clientes financeiro, filtros)
    limit: int = Query(100, ge=1, le=500),
    q: Optional[str] = None,
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Lista todos os usuários (Admin apenas)"""
    query = _query_usuarios_com_classe(db)
    
    # Filtrar por empresa
    tipo = current_user.tipo_usuario_str.lower() if current_user.tipo_usuario_str else ""
    is_master = (
        getattr(current_user, 'is_master', False) or 
        tipo == "master"
    )
    
    if is_master:
        # Master pode especificar empresa_id ou ver todas
        if empresa_id is not None:
            query = query.filter(Usuario.empresa_id == int(empresa_id))
        # Se não especificar, mostra todas (não filtra)
    else:
        # Admin/gerente vê apenas usuários de sua empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            query = query.filter(Usuario.empresa_id == empresa_id_user)
        else:
            # Se não tiver empresa_id, não mostra nenhum usuário (segurança)
            query = query.filter(Usuario.id == None)  # Retorna lista vazia
    
    if q:
        search_term = f"%{q}%"
        query = query.filter(
            or_(
                Usuario.nome.ilike(search_term),
                Usuario.cpf.ilike(search_term),
                Usuario.email.ilike(search_term)
            )
        )
    
    usuarios = query.order_by(Usuario.created_at.desc()).offset(skip).limit(limit).all()
    # Retornar via from_orm para evitar validações em dados legados (ex.: CPF legado) e incluir data_nascimento
    return [UsuarioResponse.from_orm(u) for u in usuarios]


@router.get("/search", response_model=List[UsuarioResponse])
def buscar_usuarios(
    q: str = Query(..., min_length=1),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Buscar usuários por termo (Admin apenas)"""
    search_term = f"%{q}%"
    query = _query_usuarios_com_classe(db)
    
    # Filtrar por empresa
    tipo = current_user.tipo_usuario_str.lower() if current_user.tipo_usuario_str else ""
    is_master = (
        getattr(current_user, 'is_master', False) or 
        tipo == "master"
    )
    
    if is_master:
        # Master pode especificar empresa_id ou ver todas
        if empresa_id is not None:
            query = query.filter(Usuario.empresa_id == int(empresa_id))
        # Se não especificar, mostra todas (não filtra)
    else:
        # Admin/gerente vê apenas usuários de sua empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            query = query.filter(Usuario.empresa_id == empresa_id_user)
        else:
            # Se não tiver empresa_id, não mostra nenhum usuário (segurança)
            query = query.filter(Usuario.id == None)  # Retorna lista vazia
    
    usuarios = query.filter(
        or_(
            Usuario.nome.ilike(search_term),
            Usuario.cpf.ilike(search_term),
            Usuario.email.ilike(search_term)
        )
    ).limit(50).all()
    return usuarios


@router.get("/pendentes", response_model=List[UsuarioResponse])
def listar_usuarios_pendentes(
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Listar usuários pendentes de aprovação (Admin apenas)"""
    query = _query_usuarios_com_classe(db)
    
    # Filtrar por empresa
    tipo = current_user.tipo_usuario_str.lower() if current_user.tipo_usuario_str else ""
    is_master = (
        getattr(current_user, 'is_master', False) or 
        tipo == "master"
    )
    
    if is_master:
        # Master pode especificar empresa_id ou ver todas
        if empresa_id is not None:
            query = query.filter(Usuario.empresa_id == int(empresa_id))
        # Se não especificar, mostra todas (não filtra)
    else:
        # Admin/gerente vê apenas usuários de sua empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            query = query.filter(Usuario.empresa_id == empresa_id_user)
        else:
            # Se não tiver empresa_id, não mostra nenhum usuário (segurança)
            query = query.filter(Usuario.id == None)  # Retorna lista vazia
    
    usuarios = query.filter(
        Usuario.pendente_aprovacao == True
    ).order_by(Usuario.created_at.desc()).all()
    return usuarios


@router.get("/{usuario_id}", response_model=UsuarioResponse)
def obter_usuario(
    usuario_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Obter usuário por ID (Admin apenas)"""
    query = _query_usuarios_com_classe(db)
    usuario = query.filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return UsuarioResponse.from_orm(usuario)


@router.post("", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
def criar_usuario(
    usuario_data: UsuarioCreate,
    empresa_id: Optional[int] = Query(
        None,
        description="ID da empresa (obrigatório para usuário master ao criar cadastro)",
    ),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Criar novo usuário (Admin apenas)"""
    # Verificar se email já existe
    if db.query(Usuario).filter(Usuario.email == usuario_data.email).first():
        raise HTTPException(status_code=400, detail="Email já cadastrado")
    
    # Verificar se CPF já existe
    if db.query(Usuario).filter(Usuario.cpf == usuario_data.cpf).first():
        raise HTTPException(status_code=400, detail="CPF já cadastrado")
    
    # Validar classe_id se fornecido
    if usuario_data.classe_id is not None:
        classe = db.query(Classe).filter(Classe.id == usuario_data.classe_id, Classe.ativo == True).first()
        if not classe:
            raise HTTPException(status_code=400, detail="Classe não encontrada ou inativa")
    
    # Criar usuário
    senha_hash = get_password_hash(usuario_data.senha)
    # Usar model_dump() ou dict() garantindo que None seja incluído
    try:
        usuario_dict = usuario_data.model_dump(exclude={"senha"}, exclude_none=False)
    except AttributeError:
        # Fallback para Pydantic v1
        usuario_dict = usuario_data.dict(exclude={"senha"}, exclude_none=False)
    # Garantir que data_nascimento seja incluída mesmo se None
    if hasattr(usuario_data, 'data_nascimento'):
        usuario_dict['data_nascimento'] = getattr(usuario_data, 'data_nascimento', None)
    usuario = Usuario(
        **usuario_dict,
        senha_hash=senha_hash
    )
    # Vincular empresa: master informa empresa_id na query; demais usam empresa do usuário logado
    if _is_master_user(current_user):
        if not empresa_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Informe empresa_id ao criar usuário (empresa selecionada no sistema).",
            )
        usuario.empresa_id = int(empresa_id)
    else:
        eid = getattr(current_user, "empresa_id", None)
        if eid:
            usuario.empresa_id = int(eid)
    
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    
    return usuario


@router.put("/{usuario_id}", response_model=UsuarioResponse)
def atualizar_usuario(
    usuario_id: int,
    usuario_data: UsuarioUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Atualizar usuário (Admin apenas)"""
    query = _query_usuarios_com_classe(db)
    usuario = query.filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    # Pydantic v2/v1 compat
    try:
        update_data = usuario_data.model_dump(exclude_unset=True)
    except AttributeError:
        update_data = usuario_data.dict(exclude_unset=True)
    
    # Verificar email único
    if "email" in update_data and update_data["email"] != usuario.email:
        if db.query(Usuario).filter(Usuario.email == update_data["email"]).first():
            raise HTTPException(status_code=400, detail="Email já cadastrado")
    
    # Verificar CPF único e validar apenas se o CPF mudou
    if "cpf" in update_data:
        cpf_limpo = ''.join(filter(str.isdigit, str(update_data["cpf"])))
        if cpf_limpo != usuario.cpf:
            # CPF mudou, validar dígitos verificadores
            from app.utils.validators import validar_cpf_cnpj
            valido, tipo = validar_cpf_cnpj(cpf_limpo)
            if not valido:
                raise HTTPException(status_code=400, detail="CPF/CNPJ inválido. Verifique os dígitos verificadores.")
            # Verificar se o novo CPF já está cadastrado
            if db.query(Usuario).filter(Usuario.cpf == cpf_limpo).first():
                raise HTTPException(status_code=400, detail="CPF já cadastrado")
            update_data["cpf"] = cpf_limpo
        else:
            # CPF não mudou, apenas garantir que está limpo (sem formatação)
            update_data["cpf"] = cpf_limpo
    
    # Validar classe_id se fornecido (apenas admin pode alterar)
    if "classe_id" in update_data and update_data["classe_id"] is not None:
        classe = db.query(Classe).filter(Classe.id == update_data["classe_id"], Classe.ativo == True).first()
        if not classe:
            raise HTTPException(status_code=400, detail="Classe não encontrada ou inativa")
    
    for key, value in update_data.items():
        setattr(usuario, key, value)
    
    db.commit()
    db.refresh(usuario)
    return UsuarioResponse.from_orm(usuario)


@router.delete("/{usuario_id}", status_code=status.HTTP_204_NO_CONTENT)
def desativar_usuario(
    usuario_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Desativar usuário (Admin apenas)"""
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    usuario.ativo = False
    db.commit()
    
    return None


@router.post("/{usuario_id}/ativar", response_model=UsuarioResponse)
def ativar_usuario(
    usuario_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Ativar usuário inativo (Admin e Master apenas)"""
    query = _query_usuarios_com_classe(db)
    usuario = query.filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    if usuario.ativo:
        raise HTTPException(status_code=400, detail="Usuário já está ativo")
    
    # Verificar se o usuário atual pode gerenciar este usuário específico
    is_master = (
        getattr(current_user, 'is_master', False) or
        (current_user.tipo_usuario_str and current_user.tipo_usuario_str.lower() == "master")
    )
    
    if not is_master:
        # Admin só pode ativar usuários da mesma empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user and usuario.empresa_id != empresa_id_user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Você não tem permissão para ativar usuários de outra empresa"
            )
    
    # Ativar usuário
    usuario.ativo = True
    db.commit()
    db.refresh(usuario)
    
    return UsuarioResponse.from_orm(usuario)


@router.delete("/{usuario_id}/excluir", status_code=status.HTTP_204_NO_CONTENT)
def excluir_usuario(
    usuario_id: int,
    motivo: Optional[str] = Query(None, description="Motivo da exclusão (opcional)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Excluir usuário permanentemente com log (Admin e Master apenas)"""
    query = _query_usuarios_com_classe(db)
    usuario = query.filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    # Verificar se o usuário atual pode gerenciar este usuário específico
    is_master = (
        getattr(current_user, 'is_master', False) or
        (current_user.tipo_usuario_str and current_user.tipo_usuario_str.lower() == "master")
    )
    
    if not is_master:
        # Admin só pode excluir usuários da mesma empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user and usuario.empresa_id != empresa_id_user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Você não tem permissão para excluir usuários de outra empresa"
            )
    
    # Não permitir excluir a si mesmo
    if usuario.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Você não pode excluir seu próprio usuário"
        )
    
    # Não permitir excluir usuários master (proteção adicional)
    if usuario.is_master or (usuario.tipo_usuario_str and usuario.tipo_usuario_str.lower() == "master"):
        if not is_master:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Apenas usuários master podem excluir outros usuários master"
            )
    
    # Criar log de exclusão antes de deletar
    try:
        criar_log_exclusao_usuario(
            db=db,
            usuario=usuario,
            excluido_por=current_user.id,
            motivo=motivo
        )
    except Exception as e:
        # Log do erro mas continuar com a exclusão
        print(f"Erro ao criar log de exclusão: {str(e)}")
    
    # Excluir usuário permanentemente
    db.delete(usuario)
    db.commit()
    
    return None


@router.post("/{usuario_id}/aprovar", response_model=UsuarioResponse)
def aprovar_usuario(
    usuario_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Aprovar usuário pendente (Admin apenas)"""
    query = _query_usuarios_com_classe(db)
    usuario = query.filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    if not usuario.pendente_aprovacao:
        raise HTTPException(status_code=400, detail="Usuário já foi aprovado ou não está pendente")
    
    # Aprovar usuário
    usuario.pendente_aprovacao = False
    usuario.ativo = True  # Ativar o usuário ao aprovar
    db.commit()
    db.refresh(usuario)
    
    # Enviar email de aprovação
    try:
        enviar_email_aprovacao_cadastro(
            db=db,
            email_usuario=usuario.email,
            nome_usuario=usuario.nome
        )
    except Exception as e:
        # Log do erro mas não falhar a aprovação
        print(f"Erro ao enviar email: {str(e)}")
    
    return usuario


@router.post("/{usuario_id}/negar", status_code=status.HTTP_204_NO_CONTENT)
def negar_usuario(
    usuario_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Negar/Rejeitar usuário pendente (Admin apenas)"""
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    if not usuario.pendente_aprovacao:
        raise HTTPException(status_code=400, detail="Usuário não está pendente de aprovação")
    
    # Negar usuário: remover pendência e manter inativo (ou deletar)
    # Vamos manter o registro mas desativar e remover pendência
    usuario.pendente_aprovacao = False
    usuario.ativo = False
    
    db.commit()
    
    return None


@router.get("/perfil/me", response_model=UsuarioResponse)
def obter_perfil(current_user: Usuario = Depends(get_current_user)):
    """Obter próprio perfil"""
    return current_user


@router.put("/perfil/me", response_model=UsuarioResponse)
def atualizar_perfil(
    usuario_data: UsuarioUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Atualizar próprio perfil - usuário comum não pode alterar classe"""
    update_data = usuario_data.dict(exclude_unset=True)
    
    # Remover campos que usuário comum não pode alterar (apenas admin pode alterar)
    update_data.pop("tipo_usuario", None)
    update_data.pop("ativo", None)
    update_data.pop("classe_id", None)  # Apenas admin pode alterar classe
    
    # Verificar email único
    if "email" in update_data and update_data["email"] != current_user.email:
        if db.query(Usuario).filter(Usuario.email == update_data["email"]).first():
            raise HTTPException(status_code=400, detail="Email já cadastrado")
    
    # Verificar CPF único
    if "cpf" in update_data and update_data["cpf"] != current_user.cpf:
        if db.query(Usuario).filter(Usuario.cpf == update_data["cpf"]).first():
            raise HTTPException(status_code=400, detail="CPF já cadastrado")
    
    for key, value in update_data.items():
        setattr(current_user, key, value)
    
    db.commit()
    db.refresh(current_user)
    
    return current_user


@router.put("/senha/alterar", status_code=status.HTTP_204_NO_CONTENT)
def alterar_senha(
    senha_data: UsuarioSenhaUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Alterar própria senha"""
    from app.core.security import verify_password
    
    if not verify_password(senha_data.senha_atual, current_user.senha_hash):
        raise HTTPException(status_code=400, detail="Senha atual incorreta")
    
    current_user.senha_hash = get_password_hash(senha_data.senha_nova)
    db.commit()
    
    return None


def pode_gerenciar_usuarios(usuario: Usuario) -> bool:
    """Verifica se o usuário pode gerenciar usuários (master, admin ou gerente)"""
    tipo = usuario.tipo_usuario_str.lower() if usuario.tipo_usuario_str else ""
    is_master = (
        getattr(usuario, 'is_master', False) or
        tipo == "master"
    )
    return is_master or tipo in ["admin", "gerente"]


@router.post("/{usuario_id}/enviar-reset-senha")
def enviar_reset_senha(
    usuario_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Envia email de recuperação de senha para um usuário específico (master, admin, gerente)"""
    # Verificar permissão
    if not pode_gerenciar_usuarios(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para realizar esta ação"
        )
    
    # Buscar usuário
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário não encontrado"
        )
    
    # Verificar se o usuário atual pode gerenciar este usuário específico
    is_master = (
        getattr(current_user, 'is_master', False) or
        (current_user.tipo_usuario_str and current_user.tipo_usuario_str.lower() == "master")
    )
    
    if not is_master:
        # Admin/gerente só pode gerenciar usuários da mesma empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user and usuario.empresa_id != empresa_id_user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Você não tem permissão para gerenciar usuários de outra empresa"
            )
    
    # Gerar token de recuperação
    token = secrets.token_urlsafe(32)
    usuario.token_recuperacao = token
    usuario.token_recuperacao_expira = datetime.utcnow() + timedelta(hours=24)
    db.commit()
    
    # Enviar email
    try:
        enviar_email_recuperacao_senha(
            db=db,
            email_usuario=usuario.email,
            nome_usuario=usuario.nome,
            token=token
        )
        return {"message": f"Email de recuperação de senha enviado para {usuario.email}"}
    except Exception as e:
        # Log do erro mas não falhar a operação
        print(f"Erro ao enviar email: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao enviar email: {str(e)}"
        )


@router.post("/enviar-convite-cadastro")
def enviar_convite_cadastro(
    email: str = Query(..., description="Email do novo usuário"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Envia convite de cadastro para novo usuário com empresa_id já setado (master, admin, gerente)"""
    # Verificar permissão
    if not pode_gerenciar_usuarios(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para realizar esta ação"
        )
    
    # Determinar empresa_id
    is_master = (
        getattr(current_user, 'is_master', False) or
        (current_user.tipo_usuario_str and current_user.tipo_usuario_str.lower() == "master")
    )
    
    empresa_id = None
    if is_master:
        # Master usa primeira empresa (ou pode ser ajustado para aceitar parâmetro)
        from app.models.sindicato import Sindicato
        primeira_empresa = db.query(Sindicato).order_by(Sindicato.id).first()
        if primeira_empresa:
            empresa_id = primeira_empresa.id
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Nenhuma empresa cadastrada no sistema"
            )
    else:
        # Admin/gerente usa empresa_id do usuário logado
        empresa_id = getattr(current_user, 'empresa_id', None)
        if not empresa_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Usuário não está vinculado a uma empresa"
            )
    
    # Verificar se email já existe na empresa
    usuario_existente = db.query(Usuario).filter(
        Usuario.email == email,
        Usuario.empresa_id == empresa_id
    ).first()
    if usuario_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email já cadastrado nesta empresa"
        )
    
    # Buscar dados da empresa
    from app.models.sindicato import Sindicato
    empresa = db.query(Sindicato).filter(Sindicato.id == empresa_id).first()
    if not empresa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empresa não encontrada"
        )
    
    # Gerar link de cadastro público com empresa_id
    from app.core.config import settings
    base_url = settings.FRONTEND_URL
    url_cadastro = f"{base_url}/login?empresa_id={empresa_id}&email={email}"
    
    # Enviar email de convite
    try:
        assunto = "Convite para Cadastro - ERP Sindicato"
        
        nome_empresa = empresa.nome_fantasia or empresa.razao_social
        
        corpo_html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
              <h2 style="color: #1976d2;">Convite para Cadastro</h2>
              <p>Olá!</p>
              <p>Você foi convidado para se cadastrar no sistema ERP Sindicato da empresa <strong>{nome_empresa}</strong>.</p>
              <p>Clique no botão abaixo para realizar seu cadastro:</p>
              <div style="text-align: center; margin: 30px 0;">
                <a href="{url_cadastro}" 
                   style="background-color: #1976d2; color: white; padding: 12px 30px; 
                          text-decoration: none; border-radius: 5px; display: inline-block;">
                  Realizar Cadastro
                </a>
              </div>
              <p>Ou copie e cole o link abaixo no seu navegador:</p>
              <p style="word-break: break-all; color: #666; font-size: 12px;">{url_cadastro}</p>
              <p><strong>Este convite é válido para a empresa: {nome_empresa}</strong></p>
              <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
              <p style="font-size: 12px; color: #999;">Este é um email automático, por favor não responda.</p>
            </div>
          </body>
        </html>
        """
        
        corpo_texto = f"""
        Convite para Cadastro
        
        Olá!
        
        Você foi convidado para se cadastrar no sistema ERP Sindicato da empresa {nome_empresa}.
        
        Acesse o link abaixo para realizar seu cadastro:
        
        {url_cadastro}
        
        Este convite é válido para a empresa: {nome_empresa}
        """
        
        enviar_email(
            db=db,
            destinatario=email,
            assunto=assunto,
            corpo_html=corpo_html,
            corpo_texto=corpo_texto
        )
        
        return {
            "message": f"Convite de cadastro enviado para {email}",
            "empresa": nome_empresa,
            "url_cadastro": url_cadastro
        }
    except Exception as e:
        print(f"Erro ao enviar email: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao enviar email: {str(e)}"
        )

