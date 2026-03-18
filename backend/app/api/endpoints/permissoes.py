from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from app.core.database import get_db
from app.schemas.permissao import PermissaoCreate, PermissaoUpdate, PermissaoResponse
from app.api.deps import get_current_active_admin
from app.models.permissao import Permissao
from app.models.tipo_usuario import TipoUsuario as TipoUsuarioModel
from app.models.recurso import Recurso
from app.models.usuario import Usuario

router = APIRouter()


@router.get("", response_model=List[PermissaoResponse])
def listar_permissoes(
    tipo_usuario_id: int = None,
    recurso_id: int = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Listar permissões (Admin apenas)"""
    query = db.query(Permissao).options(
        joinedload(Permissao.tipo_usuario),
        joinedload(Permissao.recurso)
    )
    
    if tipo_usuario_id:
        query = query.filter(Permissao.tipo_usuario_id == tipo_usuario_id)
    
    if recurso_id:
        query = query.filter(Permissao.recurso_id == recurso_id)
    
    permissoes = query.all()
    return permissoes


@router.get("/{permissao_id}", response_model=PermissaoResponse)
def obter_permissao(
    permissao_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Obter permissão por ID (Admin apenas)"""
    permissao = db.query(Permissao).options(
        joinedload(Permissao.tipo_usuario),
        joinedload(Permissao.recurso)
    ).filter(Permissao.id == permissao_id).first()
    
    if not permissao:
        raise HTTPException(status_code=404, detail="Permissão não encontrada")
    return permissao


@router.post("", response_model=PermissaoResponse, status_code=status.HTTP_201_CREATED)
def criar_permissao(
    permissao_data: PermissaoCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Criar nova permissão (Admin apenas)"""
    # Verificar se tipo_usuario existe
    tipo = db.query(TipoUsuarioModel).filter(TipoUsuarioModel.id == permissao_data.tipo_usuario_id).first()
    if not tipo:
        raise HTTPException(status_code=404, detail="Tipo de usuário não encontrado")
    
    # Verificar se recurso existe
    recurso = db.query(Recurso).filter(Recurso.id == permissao_data.recurso_id).first()
    if not recurso:
        raise HTTPException(status_code=404, detail="Recurso não encontrado")
    
    # Verificar se permissão já existe
    permissao_existente = db.query(Permissao).filter(
        Permissao.tipo_usuario_id == permissao_data.tipo_usuario_id,
        Permissao.recurso_id == permissao_data.recurso_id
    ).first()
    
    if permissao_existente:
        raise HTTPException(status_code=400, detail="Permissão já existe para este tipo de usuário e recurso")
    
    permissao = Permissao(**permissao_data.dict())
    db.add(permissao)
    db.commit()
    db.refresh(permissao)
    
    # Carregar relações
    permissao = db.query(Permissao).options(
        joinedload(Permissao.tipo_usuario),
        joinedload(Permissao.recurso)
    ).filter(Permissao.id == permissao.id).first()
    
    return permissao


@router.put("/{permissao_id}", response_model=PermissaoResponse)
def atualizar_permissao(
    permissao_id: int,
    permissao_data: PermissaoUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Atualizar permissão (Admin apenas)"""
    permissao = db.query(Permissao).filter(Permissao.id == permissao_id).first()
    if not permissao:
        raise HTTPException(status_code=404, detail="Permissão não encontrada")
    
    update_data = permissao_data.dict(exclude_unset=True)
    
    for key, value in update_data.items():
        setattr(permissao, key, value)
    
    db.commit()
    db.refresh(permissao)
    
    # Carregar relações
    permissao = db.query(Permissao).options(
        joinedload(Permissao.tipo_usuario),
        joinedload(Permissao.recurso)
    ).filter(Permissao.id == permissao.id).first()
    
    return permissao


@router.delete("/{permissao_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_permissao(
    permissao_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Excluir permissão (Admin apenas)"""
    permissao = db.query(Permissao).filter(Permissao.id == permissao_id).first()
    if not permissao:
        raise HTTPException(status_code=404, detail="Permissão não encontrada")
    
    db.delete(permissao)
    db.commit()
    
    return None


@router.post("/bulk", response_model=List[PermissaoResponse])
def criar_permissoes_bulk(
    tipo_usuario_id: int,
    recurso_ids: List[int],
    permissoes: dict,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Criar múltiplas permissões de uma vez (Admin apenas)"""
    # Verificar se tipo_usuario existe
    tipo = db.query(TipoUsuarioModel).filter(TipoUsuarioModel.id == tipo_usuario_id).first()
    if not tipo:
        raise HTTPException(status_code=404, detail="Tipo de usuário não encontrado")
    
    permissoes_criadas = []
    
    for recurso_id in recurso_ids:
        # Verificar se recurso existe
        recurso = db.query(Recurso).filter(Recurso.id == recurso_id).first()
        if not recurso:
            continue
        
        # Verificar se já existe
        permissao_existente = db.query(Permissao).filter(
            Permissao.tipo_usuario_id == tipo_usuario_id,
            Permissao.recurso_id == recurso_id
        ).first()
        
        if permissao_existente:
            # Atualizar existente
            permissao_existente.pode_visualizar = permissoes.get('pode_visualizar', True)
            permissao_existente.pode_criar = permissoes.get('pode_criar', False)
            permissao_existente.pode_editar = permissoes.get('pode_editar', False)
            permissao_existente.pode_excluir = permissoes.get('pode_excluir', False)
            permissoes_criadas.append(permissao_existente)
        else:
            # Criar nova
            permissao = Permissao(
                tipo_usuario_id=tipo_usuario_id,
                recurso_id=recurso_id,
                pode_visualizar=permissoes.get('pode_visualizar', True),
                pode_criar=permissoes.get('pode_criar', False),
                pode_editar=permissoes.get('pode_editar', False),
                pode_excluir=permissoes.get('pode_excluir', False)
            )
            db.add(permissao)
            permissoes_criadas.append(permissao)
    
    db.commit()
    
    # Carregar relações
    for permissao in permissoes_criadas:
        db.refresh(permissao)
    
    permissoes_com_relacoes = db.query(Permissao).options(
        joinedload(Permissao.tipo_usuario),
        joinedload(Permissao.recurso)
    ).filter(Permissao.id.in_([p.id for p in permissoes_criadas])).all()
    
    return permissoes_com_relacoes






