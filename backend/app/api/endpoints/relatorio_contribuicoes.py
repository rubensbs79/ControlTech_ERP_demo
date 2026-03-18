from typing import Optional, Literal, List
from fastapi import APIRouter, Depends, Query, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_, extract, or_
from datetime import date
from decimal import Decimal
from collections import defaultdict
import io
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.contribuicao import Contribuicao, StatusContribuicao
from app.models.usuario import Usuario
from app.models.categoria_contribuicao import CategoriaContribuicao
from app.models.sindicato import Sindicato
from app.schemas.relatorio_contribuicao import (
    RelatorioContribuicaoAnalitico,
    RelatorioContribuicaoSintetico,
    ContribuicaoAnalitica,
    ContribuicaoSinteticaData,
    ContribuicaoSinteticaCategoria,
    ContribuicaoSinteticaUsuario,
)
from app.services.export_service import gerar_csv_relatorio_contribuicoes, gerar_pdf_relatorio_contribuicoes

router = APIRouter()


def pode_ver_todas_contribuicoes(usuario: Usuario) -> bool:
    """Verifica se o usuário pode ver todas as contribuições (admin ou gerente)"""
    tipo = usuario.tipo_usuario_str.lower() if usuario.tipo_usuario_str else ""
    return tipo in ["admin", "gerente"]


@router.get("/analitico", response_model=RelatorioContribuicaoAnalitico)
def obter_relatorio_analitico(
    data_inicio: date = Query(..., description="Data inicial do período"),
    data_fim: date = Query(..., description="Data final do período"),
    agrupamento: Literal["cronologico", "categoria", "usuario"] = Query("cronologico", description="Tipo de agrupamento"),
    status_filter: Optional[str] = Query(None, description="Filtrar por status (pendente, aprovado, reprovado)"),
    categoria_id: Optional[int] = Query(None, description="Filtrar por categoria"),
    usuario_ids: Optional[List[int]] = Query(None, description="Filtrar por usuários (lista de IDs). Se vazio ou None, retorna todos"),
    classe_ids: Optional[List[int]] = Query(None, description="Filtrar por classes de usuários (lista de IDs). Se vazio ou None, retorna todos"),
    campanha_evento_id: Optional[int] = Query(None, description="Filtrar por campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter relatório analítico de contribuições"""
    
    # Criar query base
    query = db.query(Contribuicao).options(
        joinedload(Contribuicao.usuario),
        joinedload(Contribuicao.categoria),
        joinedload(Contribuicao.campanha_evento)
    ).filter(
        and_(
            Contribuicao.data_pagamento >= data_inicio,
            Contribuicao.data_pagamento <= data_fim
        )
    )
    
    # Filtros
    if status_filter:
        query = query.filter(Contribuicao.status == status_filter)
    
    if categoria_id:
        query = query.filter(Contribuicao.categoria_id == categoria_id)
    
    # Filtro por classes de usuários - se fornecido e não vazio, filtrar por essas classes
    if classe_ids and len(classe_ids) > 0:
        query = query.join(Usuario, Contribuicao.usuario_id == Usuario.id).filter(
            Usuario.classe_id.in_(classe_ids)
        )
    
    # Filtro por usuários (lista) - se fornecido e não vazio, filtrar por esses usuários
    if usuario_ids and len(usuario_ids) > 0:
        query = query.filter(Contribuicao.usuario_id.in_(usuario_ids))
    
    # Filtro por campanha/evento
    if campanha_evento_id is not None:
        query = query.filter(Contribuicao.campanha_evento_id == campanha_evento_id)
    
    # Se usuário comum, filtrar apenas suas contribuições
    if not pode_ver_todas_contribuicoes(current_user):
        query = query.filter(Contribuicao.usuario_id == current_user.id)
    
    # Ordenação baseada no agrupamento
    if agrupamento == "cronologico":
        query = query.order_by(Contribuicao.data_pagamento, Contribuicao.id)
    elif agrupamento == "categoria":
        query = query.order_by(Contribuicao.categoria_id, Contribuicao.data_pagamento, Contribuicao.id)
    elif agrupamento == "usuario":
        query = query.order_by(Contribuicao.usuario_id, Contribuicao.data_pagamento, Contribuicao.id)
    
    contribuicoes = query.all()
    
    # Converter para formato analítico
    contribuicoes_analiticas = []
    for contrib in contribuicoes:
        status_pt = {
            StatusContribuicao.PENDENTE.value: "Pendente",
            StatusContribuicao.APROVADO.value: "Aprovado",
            StatusContribuicao.REPROVADO.value: "Reprovado"
        }
        
        contribuicoes_analiticas.append(ContribuicaoAnalitica(
            data=contrib.data_pagamento,
            usuario=contrib.usuario.nome if contrib.usuario else "N/A",
            categoria=contrib.categoria.nome if contrib.categoria else "N/A",
            campanha=contrib.campanha_evento.nome if contrib.campanha_evento else None,
            valor=contrib.valor,
            status=status_pt.get(contrib.status, contrib.status),
            documento=f"#{contrib.id}",
            observacoes=contrib.observacoes
        ))
    
    # Reordenar baseado no agrupamento solicitado
    if agrupamento == "categoria":
        contribuicoes_analiticas.sort(key=lambda x: (x.categoria, x.data))
    elif agrupamento == "usuario":
        contribuicoes_analiticas.sort(key=lambda x: (x.usuario, x.data))
    # cronologico já está ordenado
    
    # Calcular totais
    total = sum(c.valor for c in contribuicoes_analiticas)
    quantidade = len(contribuicoes_analiticas)
    valor_medio = total / quantidade if quantidade > 0 else Decimal('0')
    
    # Total por status
    total_por_status = defaultdict(Decimal)
    for contrib in contribuicoes:
        total_por_status[contrib.status] += contrib.valor
    
    status_pt = {
        StatusContribuicao.PENDENTE.value: "Pendente",
        StatusContribuicao.APROVADO.value: "Aprovado",
        StatusContribuicao.REPROVADO.value: "Reprovado"
    }
    
    total_por_status_dict = {
        status_pt.get(k, k): float(v) for k, v in total_por_status.items()
    }
    
    return RelatorioContribuicaoAnalitico(
        periodo_inicio=data_inicio,
        periodo_fim=data_fim,
        agrupamento=agrupamento,
        contribuicoes=contribuicoes_analiticas,
        total=total,
        quantidade=quantidade,
        valor_medio=valor_medio,
        total_por_status=total_por_status_dict if total_por_status_dict else None
    )


@router.get("/sintetico", response_model=RelatorioContribuicaoSintetico)
def obter_relatorio_sintetico(
    data_inicio: date = Query(..., description="Data inicial do período"),
    data_fim: date = Query(..., description="Data final do período"),
    agrupamento: Literal["cronologico", "categoria", "usuario"] = Query("cronologico", description="Tipo de agrupamento"),
    status_filter: Optional[str] = Query(None, description="Filtrar por status"),
    categoria_id: Optional[int] = Query(None, description="Filtrar por categoria"),
    usuario_id: Optional[int] = Query(None, description="Filtrar por usuário"),
    classe_ids: Optional[List[int]] = Query(None, description="Filtrar por classes de usuários (lista de IDs). Se vazio ou None, retorna todos"),
    campanha_evento_id: Optional[int] = Query(None, description="Filtrar por campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter relatório sintético de contribuições"""
    
    # Query base
    query = db.query(Contribuicao).filter(
        and_(
            Contribuicao.data_pagamento >= data_inicio,
            Contribuicao.data_pagamento <= data_fim
        )
    )
    
    # Filtros
    if status_filter:
        query = query.filter(Contribuicao.status == status_filter)
    
    if categoria_id:
        query = query.filter(Contribuicao.categoria_id == categoria_id)
    
    if usuario_id:
        query = query.filter(Contribuicao.usuario_id == usuario_id)
    
    # Filtro por classes de usuários - se fornecido e não vazio, filtrar por essas classes
    if classe_ids and len(classe_ids) > 0:
        query = query.join(Usuario, Contribuicao.usuario_id == Usuario.id).filter(
            Usuario.classe_id.in_(classe_ids)
        )
    
    # Filtro por campanha/evento
    if campanha_evento_id is not None:
        query = query.filter(Contribuicao.campanha_evento_id == campanha_evento_id)
    
    # Se usuário comum, filtrar apenas suas contribuições
    if not pode_ver_todas_contribuicoes(current_user):
        query = query.filter(Contribuicao.usuario_id == current_user.id)
    
    # Calcular total geral
    total_geral = query.with_entities(func.sum(Contribuicao.valor)).scalar() or Decimal('0')
    quantidade_geral = query.count()
    
    # Agrupar conforme solicitado
    dados = []
    
    if agrupamento == "cronologico":
        # Agrupar por data
        query_agrupada = db.query(
            Contribuicao.data_pagamento,
            func.sum(Contribuicao.valor).label('total'),
            func.count(Contribuicao.id).label('quantidade')
        ).filter(
            and_(
                Contribuicao.data_pagamento >= data_inicio,
                Contribuicao.data_pagamento <= data_fim
            )
        )
        
        if status_filter:
            query_agrupada = query_agrupada.filter(Contribuicao.status == status_filter)
        if categoria_id:
            query_agrupada = query_agrupada.filter(Contribuicao.categoria_id == categoria_id)
        if usuario_id:
            query_agrupada = query_agrupada.filter(Contribuicao.usuario_id == usuario_id)
        if classe_ids and len(classe_ids) > 0:
            query_agrupada = query_agrupada.join(Usuario, Contribuicao.usuario_id == Usuario.id).filter(
                Usuario.classe_id.in_(classe_ids)
            )
        if not pode_ver_todas_contribuicoes(current_user):
            query_agrupada = query_agrupada.filter(Contribuicao.usuario_id == current_user.id)
        
        resultados = query_agrupada.group_by(Contribuicao.data_pagamento).order_by(Contribuicao.data_pagamento).all()
        
        for row in resultados:
            dados.append({
                "data": row.data_pagamento,
                "total": Decimal(str(row.total or 0)),
                "quantidade": int(row.quantidade or 0),
                "valor_medio": Decimal(str(row.total or 0)) / int(row.quantidade or 1) if row.quantidade else Decimal('0')
            })
    
    elif agrupamento == "categoria":
        # Agrupar por categoria
        query_agrupada = db.query(
            CategoriaContribuicao.nome.label('categoria'),
            CategoriaContribuicao.id.label('categoria_id'),
            func.sum(Contribuicao.valor).label('total'),
            func.count(Contribuicao.id).label('quantidade')
        ).join(Contribuicao, CategoriaContribuicao.id == Contribuicao.categoria_id).filter(
            and_(
                Contribuicao.data_pagamento >= data_inicio,
                Contribuicao.data_pagamento <= data_fim
            )
        )
        
        if status_filter:
            query_agrupada = query_agrupada.filter(Contribuicao.status == status_filter)
        if categoria_id:
            query_agrupada = query_agrupada.filter(Contribuicao.categoria_id == categoria_id)
        if usuario_id:
            query_agrupada = query_agrupada.filter(Contribuicao.usuario_id == usuario_id)
        if classe_ids and len(classe_ids) > 0:
            query_agrupada = query_agrupada.join(Usuario, Contribuicao.usuario_id == Usuario.id).filter(
                Usuario.classe_id.in_(classe_ids)
            )
        if not pode_ver_todas_contribuicoes(current_user):
            query_agrupada = query_agrupada.filter(Contribuicao.usuario_id == current_user.id)
        
        resultados = query_agrupada.group_by(CategoriaContribuicao.id, CategoriaContribuicao.nome).order_by(CategoriaContribuicao.nome).all()
        
        for row in resultados:
            total_cat = Decimal(str(row.total or 0))
            percentual = (total_cat / total_geral * 100) if total_geral > 0 else Decimal('0')
            dados.append({
                "categoria": row.categoria,
                "categoria_id": row.categoria_id,
                "total": total_cat,
                "quantidade": int(row.quantidade or 0),
                "valor_medio": total_cat / int(row.quantidade or 1) if row.quantidade else Decimal('0'),
                "percentual": percentual
            })
    
    elif agrupamento == "usuario":
        # Agrupar por usuário
        query_agrupada = db.query(
            Usuario.nome.label('usuario'),
            Usuario.id.label('usuario_id'),
            func.sum(Contribuicao.valor).label('total'),
            func.count(Contribuicao.id).label('quantidade')
        ).join(Contribuicao, Usuario.id == Contribuicao.usuario_id).filter(
            and_(
                Contribuicao.data_pagamento >= data_inicio,
                Contribuicao.data_pagamento <= data_fim
            )
        )
        
        if status_filter:
            query_agrupada = query_agrupada.filter(Contribuicao.status == status_filter)
        if categoria_id:
            query_agrupada = query_agrupada.filter(Contribuicao.categoria_id == categoria_id)
        if usuario_id:
            query_agrupada = query_agrupada.filter(Contribuicao.usuario_id == usuario_id)
        if classe_ids and len(classe_ids) > 0:
            query_agrupada = query_agrupada.filter(Usuario.classe_id.in_(classe_ids))
        if not pode_ver_todas_contribuicoes(current_user):
            query_agrupada = query_agrupada.filter(Contribuicao.usuario_id == current_user.id)
        
        resultados = query_agrupada.group_by(Usuario.id, Usuario.nome).order_by(Usuario.nome).all()
        
        for row in resultados:
            total_user = Decimal(str(row.total or 0))
            percentual = (total_user / total_geral * 100) if total_geral > 0 else Decimal('0')
            dados.append({
                "usuario": row.usuario,
                "usuario_id": row.usuario_id,
                "total": total_user,
                "quantidade": int(row.quantidade or 0),
                "valor_medio": total_user / int(row.quantidade or 1) if row.quantidade else Decimal('0'),
                "percentual": percentual
            })
    
    valor_medio = total_geral / quantidade_geral if quantidade_geral > 0 else Decimal('0')
    
    # Total por status
    query_status = db.query(
        Contribuicao.status,
        func.sum(Contribuicao.valor).label('total')
    ).filter(
        and_(
            Contribuicao.data_pagamento >= data_inicio,
            Contribuicao.data_pagamento <= data_fim
        )
    )
    
    if categoria_id:
        query_status = query_status.filter(Contribuicao.categoria_id == categoria_id)
    if usuario_id:
        query_status = query_status.filter(Contribuicao.usuario_id == usuario_id)
    if classe_ids and len(classe_ids) > 0:
        query_status = query_status.join(Usuario, Contribuicao.usuario_id == Usuario.id).filter(
            Usuario.classe_id.in_(classe_ids)
        )
    if not pode_ver_todas_contribuicoes(current_user):
        query_status = query_status.filter(Contribuicao.usuario_id == current_user.id)
    
    resultados_status = query_status.group_by(Contribuicao.status).all()
    
    status_pt = {
        StatusContribuicao.PENDENTE.value: "Pendente",
        StatusContribuicao.APROVADO.value: "Aprovado",
        StatusContribuicao.REPROVADO.value: "Reprovado"
    }
    
    total_por_status_dict = {
        status_pt.get(row.status, row.status): float(row.total or 0)
        for row in resultados_status
    }
    
    return RelatorioContribuicaoSintetico(
        periodo_inicio=data_inicio,
        periodo_fim=data_fim,
        agrupamento=agrupamento,
        dados=dados,
        total=total_geral,
        quantidade=quantidade_geral,
        valor_medio=valor_medio,
        total_por_status=total_por_status_dict if total_por_status_dict else None
    )



@router.get("/exportar/csv")
def exportar_relatorio_contribuicoes_csv(
    data_inicio: date = Query(..., description="Data inicial do período"),
    data_fim: date = Query(..., description="Data final do período"),
    agrupamento: Literal["cronologico", "categoria", "usuario"] = Query("cronologico", description="Tipo de agrupamento"),
    status_filter: Optional[str] = Query(None, description="Filtrar por status"),
    categoria_id: Optional[int] = Query(None, description="Filtrar por categoria"),
    usuario_ids: Optional[List[int]] = Query(None, description="Filtrar por usuários (lista de IDs)"),
    classe_ids: Optional[List[int]] = Query(None, description="Filtrar por classes de usuários (lista de IDs)"),
    campanha_evento_id: Optional[int] = Query(None, description="Filtrar por campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Exportar relatório de contribuições em formato CSV (apenas analítico)"""
    
    relatorio = obter_relatorio_analitico(
        data_inicio=data_inicio, data_fim=data_fim, agrupamento=agrupamento,
        status_filter=status_filter, categoria_id=categoria_id, usuario_ids=usuario_ids,
        classe_ids=classe_ids, campanha_evento_id=campanha_evento_id, db=db, current_user=current_user
    )
    
    empresa = db.query(Sindicato).first()
    empresa_nome = empresa.nome_fantasia if empresa else None
    dados_dict = relatorio.dict()
    csv_output = gerar_csv_relatorio_contribuicoes(dados_dict, "analitico", agrupamento, empresa_nome)
    nome_arquivo = f"relatorio_contribuicoes_{data_inicio}_{data_fim}_analitico_{agrupamento}.csv"
    
    def iter_csv():
        csv_output.seek(0)
        yield csv_output.read()
        csv_output.close()
    
    return StreamingResponse(
        iter_csv(),
        media_type="text/csv; charset=utf-8-sig",
        headers={"Content-Disposition": f"attachment; filename={nome_arquivo}"}
    )


@router.get("/exportar/pdf")
def exportar_relatorio_contribuicoes_pdf(
    data_inicio: date = Query(..., description="Data inicial do período"),
    data_fim: date = Query(..., description="Data final do período"),
    agrupamento: Literal["cronologico", "categoria", "usuario"] = Query("cronologico", description="Tipo de agrupamento"),
    status_filter: Optional[str] = Query(None, description="Filtrar por status"),
    categoria_id: Optional[int] = Query(None, description="Filtrar por categoria"),
    usuario_ids: Optional[List[int]] = Query(None, description="Filtrar por usuários (lista de IDs)"),
    classe_ids: Optional[List[int]] = Query(None, description="Filtrar por classes de usuários (lista de IDs)"),
    campanha_evento_id: Optional[int] = Query(None, description="Filtrar por campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Exportar relatório de contribuições em formato PDF (apenas analítico)"""
    
    relatorio = obter_relatorio_analitico(
        data_inicio=data_inicio, data_fim=data_fim, agrupamento=agrupamento,
        status_filter=status_filter, categoria_id=categoria_id, usuario_ids=usuario_ids,
        classe_ids=classe_ids, campanha_evento_id=campanha_evento_id, db=db, current_user=current_user
    )
    
    empresa = db.query(Sindicato).first()
    empresa_nome = empresa.nome_fantasia if empresa else None
    dados_dict = relatorio.dict()
    
    try:
        pdf_buffer = gerar_pdf_relatorio_contribuicoes(dados_dict, "analitico", agrupamento, empresa_nome)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar PDF: {str(e)}"
        )
    
    nome_arquivo = f"relatorio_contribuicoes_{data_inicio}_{data_fim}_analitico_{agrupamento}.pdf"
    
    def iter_pdf():
        pdf_buffer.seek(0)
        yield pdf_buffer.read()
        pdf_buffer.close()
    
    return StreamingResponse(
        iter_pdf(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={nome_arquivo}"}
    )
