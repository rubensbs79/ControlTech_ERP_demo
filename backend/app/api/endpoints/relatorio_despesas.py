from typing import Optional, Literal, List
from fastapi import APIRouter, Depends, Query, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_
from datetime import date
from decimal import Decimal
import io
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.despesa import Despesa
from app.models.usuario import Usuario
from app.models.tipo_despesa import TipoDespesa
from app.models.sindicato import Sindicato
from app.schemas.relatorio_despesa import (
    RelatorioDespesaAnalitico,
    DespesaAnalitica,
)
from app.services.export_service import gerar_csv_relatorio_despesas, gerar_pdf_relatorio_despesas

router = APIRouter()


def pode_ver_todas_despesas(usuario: Usuario) -> bool:
    """Verifica se o usuário pode ver todas as despesas (master, admin ou gerente)"""
    tipo = usuario.tipo_usuario_str.lower() if usuario.tipo_usuario_str else ""
    is_master = (
        getattr(usuario, 'is_master', False) or 
        tipo == "master"
    )
    return is_master or tipo in ["admin", "gerente"]


@router.get("/analitico", response_model=RelatorioDespesaAnalitico)
def obter_relatorio_analitico(
    data_inicio: date = Query(..., description="Data inicial do período"),
    data_fim: date = Query(..., description="Data final do período"),
    agrupamento: Literal["cronologico", "tipo", "usuario"] = Query("cronologico", description="Tipo de agrupamento"),
    tipo_id: Optional[int] = Query(None, description="Filtrar por tipo de despesa"),
    usuario_ids: Optional[List[int]] = Query(None, description="Filtrar por usuários que lançaram (lista de IDs). Se vazio ou None, retorna todos"),
    campanha_evento_id: Optional[int] = Query(None, description="Filtrar por campanha/evento"),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter relatório analítico de despesas"""
    
    # Verificar se usuário tem permissão
    if not pode_ver_todas_despesas(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado. Apenas master, administradores e gerentes podem ver despesas."
        )
    
    # Verificar se é master
    tipo = current_user.tipo_usuario_str.lower() if current_user.tipo_usuario_str else ""
    is_master = (
        getattr(current_user, 'is_master', False) or 
        tipo == "master"
    )
    
    # Criar query base
    query = db.query(Despesa).options(
        joinedload(Despesa.tipo),
        joinedload(Despesa.lancador),
        joinedload(Despesa.campanha_evento)
    ).filter(
        and_(
            Despesa.data_pagamento >= data_inicio,
            Despesa.data_pagamento <= data_fim
        )
    )
    
    # Filtrar por empresa (master pode especificar empresa_id)
    if is_master:
        if empresa_id is not None:
            query = query.filter(Despesa.empresa_id == empresa_id)
    else:
        # Usuário não-master vê apenas despesas de sua empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            query = query.filter(Despesa.empresa_id == empresa_id_user)
    
    # Filtros
    if tipo_id:
        query = query.filter(Despesa.tipo_id == tipo_id)
    
    # Filtro por usuários que lançaram (lista) - se fornecido e não vazio, filtrar por esses usuários
    if usuario_ids and len(usuario_ids) > 0:
        query = query.filter(Despesa.lancado_por.in_(usuario_ids))
    
    # Filtrar por campanha/evento
    if campanha_evento_id:
        query = query.filter(Despesa.campanha_evento_id == campanha_evento_id)
    
    # Ordenação baseada no agrupamento
    if agrupamento == "cronologico":
        query = query.order_by(Despesa.data_pagamento, Despesa.id)
    elif agrupamento == "tipo":
        query = query.order_by(Despesa.tipo_id, Despesa.data_pagamento, Despesa.id)
    elif agrupamento == "usuario":
        query = query.order_by(Despesa.lancado_por, Despesa.data_pagamento, Despesa.id)
    
    despesas = query.all()
    
    # Converter para formato analítico
    despesas_analiticas = []
    for despesa in despesas:
        despesas_analiticas.append(DespesaAnalitica(
            data=despesa.data_pagamento,
            tipo=despesa.tipo.nome if despesa.tipo else "N/A",
            campanha=despesa.campanha_evento.nome if despesa.campanha_evento else None,
            valor=despesa.valor,
            lancado_por=despesa.lancador.nome if despesa.lancador else "N/A",
            descricao=despesa.descricao,
            documento=f"#{despesa.id}"
        ))
    
    # Reordenar baseado no agrupamento solicitado
    if agrupamento == "tipo":
        despesas_analiticas.sort(key=lambda x: (x.tipo, x.data))
    elif agrupamento == "usuario":
        despesas_analiticas.sort(key=lambda x: (x.lancado_por or "N/A", x.data))
    # cronologico já está ordenado
    
    # Calcular totais
    total = sum(d.valor for d in despesas_analiticas)
    quantidade = len(despesas_analiticas)
    valor_medio = total / quantidade if quantidade > 0 else Decimal('0')
    
    return RelatorioDespesaAnalitico(
        periodo_inicio=data_inicio,
        periodo_fim=data_fim,
        agrupamento=agrupamento,
        despesas=despesas_analiticas,
        total=total,
        quantidade=quantidade,
        valor_medio=valor_medio
    )


@router.get("/exportar/csv", summary="Exportar relatório de despesas em CSV")
def exportar_relatorio_despesas_csv(
    data_inicio: date = Query(..., description="Data inicial do período"),
    data_fim: date = Query(..., description="Data final do período"),
    agrupamento: Literal["cronologico", "tipo", "usuario"] = Query("cronologico", description="Tipo de agrupamento"),
    tipo_id: Optional[int] = Query(None, description="Filtrar por tipo de despesa"),
    usuario_ids: Optional[List[int]] = Query(None, description="Filtrar por usuários (lista de IDs)"),
    campanha_evento_id: Optional[int] = Query(None, description="Filtrar por campanha/evento"),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Exporta o relatório de despesas em formato CSV (apenas analítico)."""

    relatorio_data = obter_relatorio_analitico(
        data_inicio=data_inicio, data_fim=data_fim, agrupamento=agrupamento,
        tipo_id=tipo_id, usuario_ids=usuario_ids, campanha_evento_id=campanha_evento_id,
        empresa_id=empresa_id, db=db, current_user=current_user
    )

    empresa = db.query(Sindicato).first()
    empresa_nome = empresa.nome_fantasia if empresa else "ERP Sindicato"

    csv_output = gerar_csv_relatorio_despesas(relatorio_data.dict(), "analitico", agrupamento, empresa_nome)
    nome_arquivo = f"relatorio_despesas_analitico_{agrupamento}_{data_inicio}_{data_fim}.csv"

    def iter_csv():
        csv_output.seek(0)
        yield csv_output.read()
        csv_output.close()

    return StreamingResponse(
        iter_csv(),
        media_type="text/csv; charset=utf-8-sig",
        headers={"Content-Disposition": f"attachment; filename={nome_arquivo}"}
    )


@router.get("/exportar/pdf", summary="Exportar relatório de despesas em PDF")
def exportar_relatorio_despesas_pdf(
    data_inicio: date = Query(..., description="Data inicial do período"),
    data_fim: date = Query(..., description="Data final do período"),
    agrupamento: Literal["cronologico", "tipo", "usuario"] = Query("cronologico", description="Tipo de agrupamento"),
    tipo_id: Optional[int] = Query(None, description="Filtrar por tipo de despesa"),
    usuario_ids: Optional[List[int]] = Query(None, description="Filtrar por usuários (lista de IDs)"),
    campanha_evento_id: Optional[int] = Query(None, description="Filtrar por campanha/evento"),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Exporta o relatório de despesas em formato PDF (apenas analítico)."""

    relatorio_data = obter_relatorio_analitico(
        data_inicio=data_inicio, data_fim=data_fim, agrupamento=agrupamento,
        tipo_id=tipo_id, usuario_ids=usuario_ids, campanha_evento_id=campanha_evento_id,
        empresa_id=empresa_id, db=db, current_user=current_user
    )

    empresa = db.query(Sindicato).first()
    empresa_nome = empresa.nome_fantasia if empresa else "ERP Sindicato"

    try:
        pdf_buffer = gerar_pdf_relatorio_despesas(relatorio_data.dict(), "analitico", agrupamento, empresa_nome)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar PDF: {str(e)}"
        )

    nome_arquivo = f"relatorio_despesas_analitico_{agrupamento}_{data_inicio}_{data_fim}.pdf"

    def iter_pdf():
        pdf_buffer.seek(0)
        yield pdf_buffer.read()
        pdf_buffer.close()

    return StreamingResponse(
        iter_pdf(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={nome_arquivo}"}
    )






