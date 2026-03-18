from typing import List, Optional, Union
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from datetime import date
from app.core.database import get_db
from app.schemas.log_exclusao import LogExclusaoResponse
from app.schemas.contribuicao import ContribuicaoResponse
from app.schemas.despesa import DespesaResponse
from app.api.deps import get_current_active_admin
from app.models.log_exclusao import LogExclusao
from app.models.usuario import Usuario
from app.models.contribuicao import Contribuicao
from app.services.restauracao_service import restaurar_contribuicao, restaurar_despesa

router = APIRouter()


@router.get("", response_model=List[LogExclusaoResponse])
def listar_logs_exclusao(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    tipo_registro: Optional[str] = Query(None, description="Filtrar por tipo: 'contribuicao' ou 'despesa'"),
    data_inicio: Optional[date] = None,
    data_fim: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Listar logs de exclusão (Admin apenas)"""
    query = db.query(LogExclusao)
    
    # Filtros
    if tipo_registro:
        query = query.filter(LogExclusao.tipo_registro == tipo_registro)
    
    if data_inicio:
        query = query.filter(LogExclusao.created_at >= data_inicio)
    
    if data_fim:
        query = query.filter(LogExclusao.created_at <= data_fim)
    
    logs = query.order_by(LogExclusao.created_at.desc()).offset(skip).limit(limit).all()
    
    # Adicionar relações manualmente
    for log in logs:
        log.excluidor = db.query(Usuario).filter(Usuario.id == log.excluido_por).first()
        if log.restaurado_por:
            log.restaurador = db.query(Usuario).filter(Usuario.id == log.restaurado_por).first()
    
    return logs


@router.get("/{log_id}", response_model=LogExclusaoResponse)
def obter_log_exclusao(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Obter log de exclusão específico (Admin apenas)"""
    log = db.query(LogExclusao).filter(LogExclusao.id == log_id).first()
    
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Log não encontrado"
        )
    
    # Adicionar relações
    log.excluidor = db.query(Usuario).filter(Usuario.id == log.excluido_por).first()
    if log.restaurado_por:
        log.restaurador = db.query(Usuario).filter(Usuario.id == log.restaurado_por).first()
    
    return log


@router.post("/{log_id}/restaurar", response_model=Union[ContribuicaoResponse, DespesaResponse])
def restaurar_registro(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Restaurar um registro excluído a partir do log (Admin apenas)"""
    log = db.query(LogExclusao).filter(LogExclusao.id == log_id).first()
    
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Log não encontrado"
        )
    
    if log.restaurado:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este registro já foi restaurado anteriormente"
        )
    
    try:
        if log.tipo_registro == "contribuicao":
            # Restaurar contribuição
            contribuicao = restaurar_contribuicao(db, log, current_user.id)
            db.commit()
            db.refresh(contribuicao)
            
            # Carregar relacionamentos
            contribuicao = db.query(Contribuicao).options(
                joinedload(Contribuicao.usuario),
                joinedload(Contribuicao.categoria)
            ).filter(Contribuicao.id == contribuicao.id).first()
            
            return contribuicao
        elif log.tipo_registro == "despesa":
            # Restaurar despesa
            despesa = restaurar_despesa(db, log, current_user.id)
            db.commit()
            db.refresh(despesa)
            
            # Carregar relacionamentos
            from app.models.despesa import Despesa
            despesa = db.query(Despesa).options(
                joinedload(Despesa.tipo),
                joinedload(Despesa.lancador)
            ).filter(Despesa.id == despesa.id).first()
            
            return despesa
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tipo de registro inválido"
            )
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao restaurar registro: {str(e)}"
        )
