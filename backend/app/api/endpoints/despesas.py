from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from sqlalchemy.orm import Session, joinedload
from datetime import date
from decimal import Decimal
from app.core.database import get_db
from app.schemas.despesa import DespesaCreate, DespesaUpdate, DespesaResponse
from app.api.deps import get_current_user, get_current_active_admin
from app.models.despesa import Despesa
from app.models.usuario import Usuario
from app.models.tipo_despesa import TipoDespesa
from app.services.file_service import save_upload_file, delete_file
from app.services.log_service import criar_log_exclusao_despesa

router = APIRouter()


@router.get("", response_model=List[DespesaResponse])
def listar_despesas(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    tipo_id: Optional[int] = None,
    data_inicio: Optional[date] = None,
    data_fim: Optional[date] = None,
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    campanha_evento_id: Optional[int] = Query(None, description="ID da campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Listar todas as despesas (Admin apenas)"""
    query = db.query(Despesa)
    
    # Filtrar por empresa
    is_master = (
        getattr(current_user, 'is_master', False) or 
        (hasattr(current_user, 'tipo_usuario') and str(current_user.tipo_usuario).lower() == "master") or
        (hasattr(current_user, 'tipo_usuario_str') and str(current_user.tipo_usuario_str).lower() == "master")
    )
    
    if is_master:
        # Master pode especificar empresa_id ou ver todas
        if empresa_id is not None:
            empresa_id_int = int(empresa_id)
            query = query.filter(Despesa.empresa_id == empresa_id_int)
    else:
        # Usuário normal vê apenas despesas de sua empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            query = query.filter(Despesa.empresa_id == empresa_id_user)
        else:
            # Fallback: despesas sem empresa_id (compatibilidade)
            query = query.filter((Despesa.empresa_id == None) | (Despesa.empresa_id == 1))
    
    if tipo_id:
        query = query.filter(Despesa.tipo_id == tipo_id)
    
    if data_inicio:
        query = query.filter(Despesa.data_pagamento >= data_inicio)
    
    if data_fim:
        query = query.filter(Despesa.data_pagamento <= data_fim)
    
    if campanha_evento_id:
        query = query.filter(Despesa.campanha_evento_id == campanha_evento_id)
    
    despesas = query.options(
        joinedload(Despesa.tipo),
        joinedload(Despesa.lancador),
        joinedload(Despesa.campanha_evento)
    ).order_by(Despesa.created_at.desc()).offset(skip).limit(limit).all()
    return despesas


@router.get("/{despesa_id}", response_model=DespesaResponse)
def obter_despesa(
    despesa_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Obter despesa por ID (Admin apenas)"""
    despesa = db.query(Despesa).options(
        joinedload(Despesa.tipo),
        joinedload(Despesa.lancador),
        joinedload(Despesa.campanha_evento)
    ).filter(Despesa.id == despesa_id).first()
    
    if not despesa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Despesa não encontrada"
        )
    
    return despesa


@router.post("", response_model=DespesaResponse, status_code=status.HTTP_201_CREATED)
async def criar_despesa(
    tipo_id: int = Form(...),
    valor: Decimal = Form(...),
    data_pagamento: date = Form(...),
    descricao: Optional[str] = Form(None),
    campanha_evento_id: Optional[int] = Form(None),
    comprovante: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Criar nova despesa (Admin apenas)"""
    # Verificar se o tipo existe
    tipo = db.query(TipoDespesa).filter(TipoDespesa.id == tipo_id).first()
    if not tipo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tipo de despesa não encontrado"
        )
    
    if not tipo.ativo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tipo de despesa está inativo"
        )
    
    # Validar valor
    if valor <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Valor deve ser maior que zero"
        )
    
    # Obter empresa_id do usuário (ou None se for master)
    empresa_id = None
    is_master = (
        getattr(current_user, 'is_master', False) or 
        (hasattr(current_user, 'tipo_usuario') and str(current_user.tipo_usuario).lower() == "master") or
        (hasattr(current_user, 'tipo_usuario_str') and str(current_user.tipo_usuario_str).lower() == "master")
    )
    if not is_master:
        empresa_id = getattr(current_user, 'empresa_id', None)
    
    # Se for master e não tiver empresa_id, tentar obter da campanha selecionada
    if is_master and empresa_id is None and campanha_evento_id is not None:
        from app.models.campanha_evento import CampanhaEvento
        campanha_temp = db.query(CampanhaEvento).filter(CampanhaEvento.id == campanha_evento_id).first()
        if campanha_temp:
            empresa_id = campanha_temp.empresa_id
    
    # Validar campanha_evento_id se fornecido
    campanha_evento_id_final = None
    if campanha_evento_id is not None:
        from app.models.campanha_evento import CampanhaEvento
        campanha = db.query(CampanhaEvento).filter(CampanhaEvento.id == campanha_evento_id).first()
        if not campanha:
            raise HTTPException(status_code=404, detail="Campanha/Evento não encontrada")
        # Se não for master, validar que a campanha pertence à mesma empresa
        if not is_master and empresa_id and campanha.empresa_id != empresa_id:
            raise HTTPException(status_code=400, detail="Campanha não pertence à mesma empresa")
        campanha_evento_id_final = campanha_evento_id
    
    # Se não tiver campanha_evento_id e tiver empresa_id, usar campanha padrão da empresa
    if campanha_evento_id_final is None and empresa_id:
        from app.models.campanha_evento import CampanhaEvento
        campanha_padrao = db.query(CampanhaEvento).filter(
            CampanhaEvento.empresa_id == empresa_id,
            CampanhaEvento.is_padrao == True
        ).first()
        if campanha_padrao:
            campanha_evento_id_final = campanha_padrao.id
    
    comprovante_path = None
    comprovante_nome = None
    
    # Salvar comprovante se fornecido
    try:
        if comprovante and comprovante.filename:
            comprovante_path, comprovante_nome = await save_upload_file(
                comprovante,
                current_user.id
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao processar arquivo: {str(e)}"
        )
    
    # Criar despesa
    try:
        despesa = Despesa(
            tipo_id=tipo_id,
            valor=valor,
            data_pagamento=data_pagamento,
            descricao=descricao,
            comprovante_path=comprovante_path,
            comprovante_nome=comprovante_nome,
            lancado_por=current_user.id,
            empresa_id=empresa_id,
            campanha_evento_id=campanha_evento_id_final
        )
        
        db.add(despesa)
        db.commit()
        db.refresh(despesa)
        
        # Carregar relacionamentos
        despesa = db.query(Despesa).options(
            joinedload(Despesa.tipo),
            joinedload(Despesa.lancador),
            joinedload(Despesa.campanha_evento)
        ).filter(Despesa.id == despesa.id).first()
        
        return despesa
    except Exception as e:
        db.rollback()
        # Deletar arquivo se foi salvo mas falhou ao criar despesa
        if comprovante_path:
            delete_file(comprovante_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar despesa: {str(e)}"
        )


@router.put("/{despesa_id}", response_model=DespesaResponse)
async def atualizar_despesa(
    despesa_id: int,
    tipo_id: Optional[int] = Form(None),
    valor: Optional[Decimal] = Form(None),
    data_pagamento: Optional[date] = Form(None),
    descricao: Optional[str] = Form(None),
    campanha_evento_id: Optional[int] = Form(None),
    comprovante: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Atualizar despesa (Admin apenas)"""
    despesa = db.query(Despesa).filter(Despesa.id == despesa_id).first()
    
    if not despesa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Despesa não encontrada"
        )
    
    # Preparar dados de atualização
    update_data = {}
    if tipo_id is not None:
        update_data["tipo_id"] = tipo_id
    if valor is not None:
        update_data["valor"] = valor
    if data_pagamento is not None:
        update_data["data_pagamento"] = data_pagamento
    if descricao is not None:
        update_data["descricao"] = descricao
    if campanha_evento_id is not None:
        update_data["campanha_evento_id"] = campanha_evento_id
    
    # Verificar tipo se estiver sendo atualizado
    if "tipo_id" in update_data:
        tipo = db.query(TipoDespesa).filter(TipoDespesa.id == update_data["tipo_id"]).first()
        if not tipo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tipo de despesa não encontrado"
            )
        if not tipo.ativo:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tipo de despesa está inativo"
            )
    
    # Validar valor se estiver sendo atualizado
    if "valor" in update_data and update_data["valor"] <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Valor deve ser maior que zero"
        )
    
    # Validar campanha_evento_id se estiver sendo atualizado
    if "campanha_evento_id" in update_data:
        if update_data["campanha_evento_id"] is not None:
            from app.models.campanha_evento import CampanhaEvento
            campanha = db.query(CampanhaEvento).filter(CampanhaEvento.id == update_data["campanha_evento_id"]).first()
            if not campanha:
                raise HTTPException(status_code=404, detail="Campanha/Evento não encontrada")
            if despesa.empresa_id and campanha.empresa_id != despesa.empresa_id:
                raise HTTPException(status_code=400, detail="Campanha não pertence à mesma empresa")
    
    # Processar comprovante se fornecido
    comprovante_path_antigo = despesa.comprovante_path
    
    if comprovante and comprovante.filename:
        try:
            comprovante_path_novo, comprovante_nome_novo = await save_upload_file(
                comprovante,
                current_user.id
            )
            # Deletar comprovante antigo se existir
            if comprovante_path_antigo:
                try:
                    delete_file(comprovante_path_antigo)
                except Exception:
                    pass  # Ignorar erro ao deletar arquivo antigo
            update_data["comprovante_path"] = comprovante_path_novo
            update_data["comprovante_nome"] = comprovante_nome_novo
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao processar arquivo: {str(e)}"
            )
    
    # Aplicar atualizações
    for key, value in update_data.items():
        setattr(despesa, key, value)
    
    try:
        db.commit()
        db.refresh(despesa)
    except Exception as e:
        db.rollback()
        # Se falhou e salvou novo comprovante, tentar deletar
        if comprovante and comprovante.filename and "comprovante_path" in update_data:
            try:
                delete_file(update_data["comprovante_path"])
            except Exception:
                pass
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao atualizar despesa: {str(e)}"
        )
    
    # Carregar relacionamentos
    despesa = db.query(Despesa).options(
        joinedload(Despesa.tipo),
        joinedload(Despesa.lancador),
        joinedload(Despesa.campanha_evento)
    ).filter(Despesa.id == despesa.id).first()
    
    return despesa


@router.delete("/{despesa_id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_despesa(
    despesa_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Deletar despesa (Admin apenas)"""
    # Carregar despesa com relacionamentos
    despesa = db.query(Despesa).options(
        joinedload(Despesa.tipo),
        joinedload(Despesa.lancador),
        joinedload(Despesa.campanha_evento)
    ).filter(Despesa.id == despesa_id).first()
    
    if not despesa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Despesa não encontrada"
        )
    
    try:
        # Criar log antes de excluir
        criar_log_exclusao_despesa(
            db=db,
            despesa=despesa,
            excluido_por=current_user.id,
            motivo=None
        )
        
        # Deletar comprovante se existir
        if despesa.comprovante_path:
            delete_file(despesa.comprovante_path)
        
        # Excluir registro
        db.delete(despesa)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao excluir despesa: {str(e)}"
        )
    
    return None

