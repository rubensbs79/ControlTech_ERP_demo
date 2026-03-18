from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.tipo_usuario import TipoUsuarioCreate, TipoUsuarioUpdate, TipoUsuarioResponse
from app.api.deps import get_current_active_admin
from app.models.tipo_usuario import TipoUsuario as TipoUsuarioModel
from app.models.usuario import Usuario

router = APIRouter()


@router.get("", response_model=List[TipoUsuarioResponse])
def listar_tipos_usuario(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Listar todos os tipos de usuário (Admin apenas)"""
    tipos = db.query(TipoUsuarioModel).order_by(TipoUsuarioModel.nome).all()
    return tipos


@router.get("/{tipo_id}", response_model=TipoUsuarioResponse)
def obter_tipo_usuario(
    tipo_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Obter tipo de usuário por ID (Admin apenas)"""
    tipo = db.query(TipoUsuarioModel).filter(TipoUsuarioModel.id == tipo_id).first()
    if not tipo:
        raise HTTPException(status_code=404, detail="Tipo de usuário não encontrado")
    return tipo


@router.post("", response_model=TipoUsuarioResponse, status_code=status.HTTP_201_CREATED)
def criar_tipo_usuario(
    tipo_data: TipoUsuarioCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Criar novo tipo de usuário (Admin apenas)"""
    # Verificar se nome já existe
    if db.query(TipoUsuarioModel).filter(TipoUsuarioModel.nome == tipo_data.nome).first():
        raise HTTPException(status_code=400, detail="Tipo de usuário com este nome já existe")
    
    tipo = TipoUsuarioModel(**tipo_data.dict())
    db.add(tipo)
    db.commit()
    db.refresh(tipo)
    
    return tipo


@router.put("/{tipo_id}", response_model=TipoUsuarioResponse)
def atualizar_tipo_usuario(
    tipo_id: int,
    tipo_data: TipoUsuarioUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Atualizar tipo de usuário (Admin apenas)"""
    tipo = db.query(TipoUsuarioModel).filter(TipoUsuarioModel.id == tipo_id).first()
    if not tipo:
        raise HTTPException(status_code=404, detail="Tipo de usuário não encontrado")
    
    update_data = tipo_data.dict(exclude_unset=True)
    
    # Verificar nome único
    if "nome" in update_data and update_data["nome"] != tipo.nome:
        if db.query(TipoUsuarioModel).filter(TipoUsuarioModel.nome == update_data["nome"]).first():
            raise HTTPException(status_code=400, detail="Tipo de usuário com este nome já existe")
    
    for key, value in update_data.items():
        setattr(tipo, key, value)
    
    db.commit()
    db.refresh(tipo)
    
    return tipo


@router.delete("/{tipo_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_tipo_usuario(
    tipo_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Excluir tipo de usuário (Admin apenas)"""
    tipo = db.query(TipoUsuarioModel).filter(TipoUsuarioModel.id == tipo_id).first()
    if not tipo:
        raise HTTPException(status_code=404, detail="Tipo de usuário não encontrado")
    
    # Verificar se há usuários usando este tipo
    from app.models.usuario import Usuario
    usuarios_com_tipo = db.query(Usuario).filter(Usuario.tipo_usuario == tipo.nome).count()
    if usuarios_com_tipo > 0:
        raise HTTPException(
            status_code=400, 
            detail=f"Não é possível excluir. Existem {usuarios_com_tipo} usuário(s) com este tipo."
        )
    
    db.delete(tipo)
    db.commit()
    
    return None






