from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_active_admin
from app.models.classe import Classe
from app.models.usuario import Usuario
from app.schemas.classe import ClasseCreate, ClasseUpdate, ClasseResponse

router = APIRouter()


@router.get("", response_model=List[ClasseResponse])
def listar_classes(
    empresa_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Listar classes ativas (público para cadastro). Opcionalmente filtrar por empresa_id"""
    query = db.query(Classe).filter(Classe.ativo == True)
    
    if empresa_id is not None:
        query = query.filter(Classe.empresa_id == empresa_id)
    
    classes = query.order_by(Classe.nome).all()
    return classes


@router.get("/todos", response_model=List[ClasseResponse])
def listar_todas_classes(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Listar todas as classes, incluindo inativas (Admin apenas)"""
    classes = db.query(Classe).order_by(Classe.nome).all()
    return classes


@router.post("", response_model=ClasseResponse, status_code=status.HTTP_201_CREATED)
def criar_classe(
    classe_data: ClasseCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Criar classe (Admin apenas)"""
    classe_existente = db.query(Classe).filter(
        Classe.nome == classe_data.nome
    ).first()
    
    if classe_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe uma classe com este nome"
        )
    
    classe = Classe(**classe_data.dict())
    db.add(classe)
    db.commit()
    db.refresh(classe)
    return classe


@router.put("/{classe_id}", response_model=ClasseResponse)
def atualizar_classe(
    classe_id: int,
    classe_data: ClasseUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Atualizar classe (Admin apenas)"""
    classe = db.query(Classe).filter(Classe.id == classe_id).first()
    
    if not classe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Classe não encontrada"
        )
    
    update_data = classe_data.dict(exclude_unset=True)
    
    if "nome" in update_data and update_data["nome"] != classe.nome:
        classe_existente = db.query(Classe).filter(
            Classe.nome == update_data["nome"],
            Classe.id != classe_id
        ).first()
        
        if classe_existente:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Já existe uma classe com este nome"
            )
    
    for key, value in update_data.items():
        setattr(classe, key, value)
    
    db.commit()
    db.refresh(classe)
    return classe


@router.delete("/{classe_id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_classe(
    classe_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Deletar classe (Admin apenas) - desativa ao invés de deletar"""
    classe = db.query(Classe).filter(Classe.id == classe_id).first()
    
    if not classe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Classe não encontrada"
        )
    
    # Verificar se há usuários usando esta classe
    usuarios_count = db.query(Usuario).filter(Usuario.classe_id == classe_id).count()
    
    if usuarios_count > 0:
        # Não permite deletar se houver usuários usando
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não é possível deletar uma classe que possui usuários vinculados. Desative a classe ao invés de deletá-la."
        )
    
    db.delete(classe)
    db.commit()
    
    return None




