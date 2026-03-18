from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.recurso import RecursoCreate, RecursoUpdate, RecursoResponse
from app.api.deps import get_current_active_admin
from app.models.recurso import Recurso
from app.models.usuario import Usuario

router = APIRouter()


@router.get("", response_model=List[RecursoResponse])
def listar_recursos(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Listar todos os recursos (Admin apenas)"""
    recursos = db.query(Recurso).order_by(Recurso.nome).all()
    return recursos


@router.get("/{recurso_id}", response_model=RecursoResponse)
def obter_recurso(
    recurso_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Obter recurso por ID (Admin apenas)"""
    recurso = db.query(Recurso).filter(Recurso.id == recurso_id).first()
    if not recurso:
        raise HTTPException(status_code=404, detail="Recurso não encontrado")
    return recurso


@router.post("", response_model=RecursoResponse, status_code=status.HTTP_201_CREATED)
def criar_recurso(
    recurso_data: RecursoCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Criar novo recurso (Admin apenas)"""
    # Verificar se código já existe
    if db.query(Recurso).filter(Recurso.codigo == recurso_data.codigo).first():
        raise HTTPException(status_code=400, detail="Recurso com este código já existe")
    
    recurso = Recurso(**recurso_data.dict())
    db.add(recurso)
    db.commit()
    db.refresh(recurso)
    
    return recurso


@router.put("/{recurso_id}", response_model=RecursoResponse)
def atualizar_recurso(
    recurso_id: int,
    recurso_data: RecursoUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Atualizar recurso (Admin apenas)"""
    recurso = db.query(Recurso).filter(Recurso.id == recurso_id).first()
    if not recurso:
        raise HTTPException(status_code=404, detail="Recurso não encontrado")
    
    update_data = recurso_data.dict(exclude_unset=True)
    
    # Verificar código único
    if "codigo" in update_data and update_data["codigo"] != recurso.codigo:
        if db.query(Recurso).filter(Recurso.codigo == update_data["codigo"]).first():
            raise HTTPException(status_code=400, detail="Recurso com este código já existe")
    
    for key, value in update_data.items():
        setattr(recurso, key, value)
    
    db.commit()
    db.refresh(recurso)
    
    return recurso


@router.delete("/{recurso_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_recurso(
    recurso_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Excluir recurso (Admin apenas)"""
    recurso = db.query(Recurso).filter(Recurso.id == recurso_id).first()
    if not recurso:
        raise HTTPException(status_code=404, detail="Recurso não encontrado")
    
    db.delete(recurso)
    db.commit()
    
    return None






