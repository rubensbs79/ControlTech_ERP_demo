from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_active_admin
from app.models.categoria_contribuicao import CategoriaContribuicao
from app.models.usuario import Usuario
from pydantic import BaseModel, Field

router = APIRouter()


class CategoriaBase(BaseModel):
    nome: str = Field(..., min_length=1, max_length=100)
    descricao: Optional[str] = None


class CategoriaCreate(CategoriaBase):
    pass


class CategoriaUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=1, max_length=100)
    descricao: Optional[str] = None
    ativo: Optional[bool] = None


class CategoriaResponse(CategoriaBase):
    id: int
    ativo: bool

    class Config:
        from_attributes = True


@router.get("", response_model=List[CategoriaResponse])
def listar_categorias(db: Session = Depends(get_db)):
    """Listar categorias de contribuição ativas (público)"""
    categorias = db.query(CategoriaContribuicao).filter(
        CategoriaContribuicao.ativo == True
    ).all()
    return categorias


@router.get("/todos", response_model=List[CategoriaResponse])
def listar_todas_categorias(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Listar todas as categorias, incluindo inativas (Admin apenas)"""
    categorias = db.query(CategoriaContribuicao).order_by(CategoriaContribuicao.nome).all()
    return categorias


@router.post("", response_model=CategoriaResponse, status_code=status.HTTP_201_CREATED)
def criar_categoria(
    categoria_data: CategoriaCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Criar categoria (Admin apenas)"""
    categoria_existente = db.query(CategoriaContribuicao).filter(
        CategoriaContribuicao.nome == categoria_data.nome
    ).first()
    
    if categoria_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe uma categoria com este nome"
        )
    
    categoria = CategoriaContribuicao(**categoria_data.dict())
    db.add(categoria)
    db.commit()
    db.refresh(categoria)
    return categoria


@router.put("/{categoria_id}", response_model=CategoriaResponse)
def atualizar_categoria(
    categoria_id: int,
    categoria_data: CategoriaUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Atualizar categoria (Admin apenas)"""
    categoria = db.query(CategoriaContribuicao).filter(CategoriaContribuicao.id == categoria_id).first()
    
    if not categoria:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoria não encontrada"
        )
    
    update_data = categoria_data.dict(exclude_unset=True)
    
    if "nome" in update_data and update_data["nome"] != categoria.nome:
        categoria_existente = db.query(CategoriaContribuicao).filter(
            CategoriaContribuicao.nome == update_data["nome"],
            CategoriaContribuicao.id != categoria_id
        ).first()
        
        if categoria_existente:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Já existe uma categoria com este nome"
            )
    
    for key, value in update_data.items():
        setattr(categoria, key, value)
    
    db.commit()
    db.refresh(categoria)
    return categoria


@router.delete("/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_categoria(
    categoria_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Deletar categoria (Admin apenas) - desativa ao invés de deletar"""
    categoria = db.query(CategoriaContribuicao).filter(CategoriaContribuicao.id == categoria_id).first()
    
    if not categoria:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoria não encontrada"
        )
    
    from app.models.contribuicao import Contribuicao
    contribuicoes_count = db.query(Contribuicao).filter(Contribuicao.categoria_id == categoria_id).count()
    
    if contribuicoes_count > 0:
        categoria.ativo = False
        db.commit()
    else:
        db.delete(categoria)
        db.commit()
    
    return None
