from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_active_admin
from app.models.tipo_despesa import TipoDespesa
from app.schemas.tipo_despesa import TipoDespesaCreate, TipoDespesaUpdate, TipoDespesaResponse
from app.models.usuario import Usuario

router = APIRouter()


@router.get("", response_model=List[TipoDespesaResponse])
def listar_tipos_despesa(db: Session = Depends(get_db)):
    """Listar tipos de despesa (público)"""
    tipos = db.query(TipoDespesa).filter(
        TipoDespesa.ativo == True
    ).all()
    return tipos


@router.get("/todos", response_model=List[TipoDespesaResponse])
def listar_todos_tipos_despesa(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Listar todos os tipos de despesa, incluindo inativos (Admin apenas)"""
    tipos = db.query(TipoDespesa).order_by(TipoDespesa.nome).all()
    return tipos


@router.post("", response_model=TipoDespesaResponse, status_code=status.HTTP_201_CREATED)
def criar_tipo_despesa(
    tipo_data: TipoDespesaCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Criar tipo de despesa (Admin apenas)"""
    # Verificar se já existe tipo com mesmo nome
    tipo_existente = db.query(TipoDespesa).filter(
        TipoDespesa.nome == tipo_data.nome
    ).first()
    
    if tipo_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe um tipo de despesa com este nome"
        )
    
    tipo = TipoDespesa(**tipo_data.dict())
    db.add(tipo)
    db.commit()
    db.refresh(tipo)
    return tipo


@router.put("/{tipo_id}", response_model=TipoDespesaResponse)
def atualizar_tipo_despesa(
    tipo_id: int,
    tipo_data: TipoDespesaUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Atualizar tipo de despesa (Admin apenas)"""
    tipo = db.query(TipoDespesa).filter(TipoDespesa.id == tipo_id).first()
    
    if not tipo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tipo de despesa não encontrado"
        )
    
    update_data = tipo_data.dict(exclude_unset=True)
    
    # Verificar se o novo nome já existe em outro tipo
    if "nome" in update_data and update_data["nome"] != tipo.nome:
        tipo_existente = db.query(TipoDespesa).filter(
            TipoDespesa.nome == update_data["nome"],
            TipoDespesa.id != tipo_id
        ).first()
        
        if tipo_existente:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Já existe um tipo de despesa com este nome"
            )
    
    for key, value in update_data.items():
        setattr(tipo, key, value)
    
    db.commit()
    db.refresh(tipo)
    return tipo


@router.delete("/{tipo_id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_tipo_despesa(
    tipo_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Deletar tipo de despesa (Admin apenas) - desativa ao invés de deletar"""
    tipo = db.query(TipoDespesa).filter(TipoDespesa.id == tipo_id).first()
    
    if not tipo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tipo de despesa não encontrado"
        )
    
    # Verificar se há despesas associadas
    from app.models.despesa import Despesa
    despesas_count = db.query(Despesa).filter(Despesa.tipo_id == tipo_id).count()
    
    if despesas_count > 0:
        # Desativar ao invés de deletar
        tipo.ativo = False
        db.commit()
    else:
        # Se não há despesas, pode deletar
        db.delete(tipo)
        db.commit()
    
    return None






