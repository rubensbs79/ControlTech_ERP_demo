from typing import Optional, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract, and_, or_
from datetime import date, datetime
from decimal import Decimal
from app.core.database import get_db
from app.schemas.dashboard import (
    DashboardMetricas,
    GraficoMensal,
    GraficoMensalItem,
    GraficoCategoria,
    GraficoCategoriaItem,
    GraficoStatus,
    GraficoStatusItem
)
from app.api.deps import get_current_user
from app.api.tenant_scope import empresa_id_master_ou_parametro
from app.models.contribuicao import Contribuicao, StatusContribuicao
from app.models.usuario import Usuario
from app.models.categoria_contribuicao import CategoriaContribuicao
from app.models.despesa import Despesa

router = APIRouter()


def pode_ver_todas_contribuicoes(usuario: Usuario) -> bool:
    """Verifica se o usuário pode ver todas as contribuições (admin ou gerente)"""
    tipo = usuario.tipo_usuario_str.lower() if usuario.tipo_usuario_str else ""
    return tipo in ["admin", "gerente"]


@router.get("/metricas", response_model=DashboardMetricas)
def obter_metricas(
    data_inicio: Optional[date] = None,
    data_fim: Optional[date] = None,
    classe_ids: Optional[List[int]] = Query(None, description="Filtrar por classes de usuários (lista de IDs). Se vazio ou None, retorna todos"),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    campanha_evento_id: Optional[int] = Query(None, description="ID da campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter métricas do dashboard"""
    # Verificar se é master
    is_master = (
        getattr(current_user, 'is_master', False) or 
        (hasattr(current_user, 'tipo_usuario') and str(current_user.tipo_usuario).lower() == "master") or
        (hasattr(current_user, 'tipo_usuario_str') and str(current_user.tipo_usuario_str).lower() == "master")
    )
    empresa_efetiva = empresa_id_master_ou_parametro(db, current_user, empresa_id)

    # Função auxiliar para criar query base
    # Para "Meu Dashboard": se não passar empresa_id nem classe_ids, filtra apenas pelo usuário atual
    # Para "Dashboard Administrativo": filtra por empresa, mas NÃO por usuário específico
    def criar_query_base(filtrar_apenas_usuario_logado=False):
        query = db.query(Contribuicao)
        if data_inicio:
            query = query.filter(Contribuicao.data_pagamento >= data_inicio)
        if data_fim:
            query = query.filter(Contribuicao.data_pagamento <= data_fim)
        if classe_ids and len(classe_ids) > 0:
            query = query.join(Usuario, Contribuicao.usuario_id == Usuario.id).filter(
                Usuario.classe_id.in_(classe_ids)
            )
        # Filtrar por empresa e usuário
        if filtrar_apenas_usuario_logado:
            # "Meu Dashboard": sempre filtrar pelo usuário logado e pela empresa dele
            query = query.filter(Contribuicao.usuario_id == current_user.id)
            empresa_id_user = getattr(current_user, 'empresa_id', None)
            if empresa_id_user:
                # Filtrar apenas contribuições da empresa do usuário
                query = query.filter(Contribuicao.empresa_id == empresa_id_user)
        elif is_master:
            # Master: filtrar por empresa_id se fornecido, senão não filtra por empresa
            if empresa_efetiva is not None:
                query = query.filter(Contribuicao.empresa_id == int(empresa_efetiva))
        else:
            # Dashboard Administrativo para admin/gerente: filtrar por empresa do usuário logado
            # MAS NÃO filtrar por usuário específico - mostra TODAS as contribuições da empresa
            empresa_id_user = getattr(current_user, 'empresa_id', None)
            if empresa_id_user:
                query = query.filter(Contribuicao.empresa_id == empresa_id_user)
            else:
                # Se não tiver empresa_id, não retorna nada (segurança)
                query = query.filter(Contribuicao.id == None)
        # Filtrar por campanha/evento
        if campanha_evento_id is not None:
            query = query.filter(Contribuicao.campanha_evento_id == campanha_evento_id)
        return query
    
    # Determinar se deve filtrar apenas pelo usuário logado
    # Se não passar empresa_id nem classe_ids, E o usuário for comum, assume que é "Meu Dashboard"
    # Se não passar empresa_id nem classe_ids, E o usuário for admin/gerente/master, assume que é "Dashboard Administrativo"
    pode_ver_todas = pode_ver_todas_contribuicoes(current_user) or is_master
    filtrar_apenas_usuario_logado = (empresa_efetiva is None and (not classe_ids or len(classe_ids) == 0) and not pode_ver_todas)
    
    # DEBUG: Log para investigar problema
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"Dashboard - User: {current_user.email} (ID: {current_user.id}), Empresa: {current_user.empresa_id}, Tipo: {current_user.tipo_usuario_str}")
    logger.info(f"Dashboard - Filtrar apenas usuário: {filtrar_apenas_usuario_logado}, Data inicio: {data_inicio}, Data fim: {data_fim}")
    
    # Total arrecadado (aprovado)
    query_aprovado = criar_query_base(filtrar_apenas_usuario_logado)
    
    # DEBUG: Contar contribuições na query
    try:
        count_debug = query_aprovado.count()
        logger.info(f"Dashboard - Contribuições encontradas na query (antes de filtrar por status): {count_debug}")
    except:
        pass
    total_aprovado = query_aprovado.filter(
        Contribuicao.status == StatusContribuicao.APROVADO.value
    ).with_entities(
        func.coalesce(func.sum(Contribuicao.valor), Decimal('0'))
    ).scalar() or Decimal('0')
    
    # Total pendente
    query_pendente = criar_query_base(filtrar_apenas_usuario_logado)
    total_pendente = query_pendente.filter(
        Contribuicao.status == StatusContribuicao.PENDENTE.value
    ).with_entities(
        func.coalesce(func.sum(Contribuicao.valor), Decimal('0'))
    ).scalar() or Decimal('0')
    
    # Total reprovado
    query_reprovado = criar_query_base(filtrar_apenas_usuario_logado)
    total_reprovado = query_reprovado.filter(
        Contribuicao.status == StatusContribuicao.REPROVADO.value
    ).with_entities(
        func.coalesce(func.sum(Contribuicao.valor), Decimal('0'))
    ).scalar() or Decimal('0')
    
    # Total arrecadado (aprovado + pendente)
    total_arrecadado = total_aprovado + total_pendente
    
    # Quantidade de contribuições
    query_count = criar_query_base(filtrar_apenas_usuario_logado)
    quantidade = query_count.count()
    
    # Despesas (não incluir no "Meu Dashboard" - apenas no Dashboard Administrativo)
    total_despesas = Decimal('0')
    quantidade_despesas = 0
    
    # Não mostrar despesas no "Meu Dashboard"
    if not filtrar_apenas_usuario_logado:
        if pode_ver_todas_contribuicoes(current_user) or is_master:
            despesas_query = db.query(Despesa)
            
            # Filtrar por período se fornecido
            if data_inicio:
                despesas_query = despesas_query.filter(Despesa.data_pagamento >= data_inicio)
            if data_fim:
                despesas_query = despesas_query.filter(Despesa.data_pagamento <= data_fim)
            
            # Filtrar por empresa
            if is_master:
                if empresa_efetiva is not None:
                    despesas_query = despesas_query.filter(Despesa.empresa_id == int(empresa_efetiva))
            else:
                empresa_id_user = getattr(current_user, 'empresa_id', None)
                if empresa_id_user:
                    despesas_query = despesas_query.filter(Despesa.empresa_id == empresa_id_user)
                else:
                    # Se não tiver empresa_id, não retorna nada (segurança)
                    despesas_query = despesas_query.filter(Despesa.id == None)
            
            # Filtrar por campanha/evento
            if campanha_evento_id is not None:
                despesas_query = despesas_query.filter(Despesa.campanha_evento_id == campanha_evento_id)
            
            total_despesas = despesas_query.with_entities(
                func.coalesce(func.sum(Despesa.valor), Decimal('0'))
            ).scalar() or Decimal('0')
            
            quantidade_despesas = despesas_query.count()
    
    # Saldo financeiro = Contribuições aprovadas - Despesas
    saldo_financeiro = total_aprovado - total_despesas
    
    return DashboardMetricas(
        total_arrecadado=total_arrecadado,
        total_pendente=total_pendente,
        total_aprovado=total_aprovado,
        total_reprovado=total_reprovado,
        quantidade_contribuicoes=quantidade,
        total_despesas=total_despesas,
        quantidade_despesas=quantidade_despesas,
        saldo_financeiro=saldo_financeiro
    )


@router.get("/graficos/mensal", response_model=GraficoMensal)
def obter_grafico_mensal(
    data_inicio: Optional[date] = None,
    data_fim: Optional[date] = None,
    classe_ids: Optional[List[int]] = Query(None, description="Filtrar por classes de usuários (lista de IDs). Se vazio ou None, retorna todos"),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    campanha_evento_id: Optional[int] = Query(None, description="ID da campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter dados para gráfico mensal"""
    is_master = (
        getattr(current_user, 'is_master', False) or 
        (hasattr(current_user, 'tipo_usuario') and str(current_user.tipo_usuario).lower() == "master") or
        (hasattr(current_user, 'tipo_usuario_str') and str(current_user.tipo_usuario_str).lower() == "master")
    )
    empresa_efetiva = empresa_id_master_ou_parametro(db, current_user, empresa_id)

    # Determinar se deve filtrar apenas pelo usuário logado
    # Se não passar empresa_id nem classe_ids, E o usuário for comum, assume que é "Meu Dashboard"
    # Se não passar empresa_id nem classe_ids, E o usuário for admin/gerente/master, assume que é "Dashboard Administrativo"
    pode_ver_todas = pode_ver_todas_contribuicoes(current_user) or is_master
    filtrar_apenas_usuario_logado = (empresa_efetiva is None and (not classe_ids or len(classe_ids) == 0) and not pode_ver_todas)
    
    query = db.query(
        extract('year', Contribuicao.data_pagamento).label('ano'),
        extract('month', Contribuicao.data_pagamento).label('mes'),
        func.sum(Contribuicao.valor).label('valor')
    ).filter(Contribuicao.status == StatusContribuicao.APROVADO.value)
    
    # Filtrar por período
    if data_inicio:
        query = query.filter(Contribuicao.data_pagamento >= data_inicio)
    if data_fim:
        query = query.filter(Contribuicao.data_pagamento <= data_fim)
    
    # Filtro por classes de usuários
    if classe_ids and len(classe_ids) > 0:
        query = query.join(Usuario, Contribuicao.usuario_id == Usuario.id).filter(
            Usuario.classe_id.in_(classe_ids)
        )
    
    # Filtrar por empresa e usuário
    if filtrar_apenas_usuario_logado:
        # "Meu Dashboard": sempre filtrar pelo usuário logado e pela empresa dele
        query = query.filter(Contribuicao.usuario_id == current_user.id)
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            # Filtrar apenas contribuições da empresa do usuário
            query = query.filter(Contribuicao.empresa_id == empresa_id_user)
    elif is_master:
        if empresa_efetiva is not None:
            query = query.filter(Contribuicao.empresa_id == int(empresa_efetiva))
    else:
        # Admin/gerente vê todas as contribuições da sua empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            query = query.filter(Contribuicao.empresa_id == empresa_id_user)
        else:
            # Se não tiver empresa_id, não retorna nada (segurança)
            query = query.filter(Contribuicao.id == None)
    
    # Filtrar por campanha/evento
    if campanha_evento_id is not None:
        query = query.filter(Contribuicao.campanha_evento_id == campanha_evento_id)
    
    resultados = query.group_by('ano', 'mes').order_by('ano', 'mes').all()
    
    meses_pt = {
        1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr",
        5: "Mai", 6: "Jun", 7: "Jul", 8: "Ago",
        9: "Set", 10: "Out", 11: "Nov", 12: "Dez"
    }
    
    dados = [
        GraficoMensalItem(
            mes=f"{meses_pt[int(row.mes)]}/{int(row.ano)}",
            valor=Decimal(str(row.valor or 0))
        )
        for row in resultados if row.valor is not None
    ]
    
    return GraficoMensal(dados=dados)


@router.get("/graficos/categoria", response_model=GraficoCategoria)
def obter_grafico_categoria(
    data_inicio: Optional[date] = None,
    data_fim: Optional[date] = None,
    classe_ids: Optional[List[int]] = Query(None, description="Filtrar por classes de usuários (lista de IDs). Se vazio ou None, retorna todos"),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    campanha_evento_id: Optional[int] = Query(None, description="ID da campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter dados para gráfico por categoria"""
    is_master = (
        getattr(current_user, 'is_master', False) or 
        (hasattr(current_user, 'tipo_usuario') and str(current_user.tipo_usuario).lower() == "master") or
        (hasattr(current_user, 'tipo_usuario_str') and str(current_user.tipo_usuario_str).lower() == "master")
    )
    empresa_efetiva = empresa_id_master_ou_parametro(db, current_user, empresa_id)

    # Determinar se deve filtrar apenas pelo usuário logado
    # Se não passar empresa_id nem classe_ids, E o usuário for comum, assume que é "Meu Dashboard"
    # Se não passar empresa_id nem classe_ids, E o usuário for admin/gerente/master, assume que é "Dashboard Administrativo"
    pode_ver_todas = pode_ver_todas_contribuicoes(current_user) or is_master
    filtrar_apenas_usuario_logado = (empresa_efetiva is None and (not classe_ids or len(classe_ids) == 0) and not pode_ver_todas)
    
    query = db.query(
        CategoriaContribuicao.nome.label('categoria'),
        func.sum(Contribuicao.valor).label('valor'),
        func.count(Contribuicao.id).label('quantidade')
    ).join(Contribuicao, CategoriaContribuicao.id == Contribuicao.categoria_id).filter(
        Contribuicao.status == StatusContribuicao.APROVADO.value
    )
    
    # Filtrar por período
    if data_inicio:
        query = query.filter(Contribuicao.data_pagamento >= data_inicio)
    if data_fim:
        query = query.filter(Contribuicao.data_pagamento <= data_fim)
    
    # Filtro por classes de usuários
    if classe_ids and len(classe_ids) > 0:
        query = query.join(Usuario, Contribuicao.usuario_id == Usuario.id).filter(
            Usuario.classe_id.in_(classe_ids)
        )
    
    # Filtrar por empresa e usuário
    if filtrar_apenas_usuario_logado:
        # "Meu Dashboard": sempre filtrar pelo usuário logado e pela empresa dele
        query = query.filter(Contribuicao.usuario_id == current_user.id)
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            # Filtrar apenas contribuições da empresa do usuário
            query = query.filter(Contribuicao.empresa_id == empresa_id_user)
    elif is_master:
        if empresa_efetiva is not None:
            query = query.filter(Contribuicao.empresa_id == int(empresa_efetiva))
    else:
        # Admin/gerente vê todas as contribuições da sua empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            query = query.filter(Contribuicao.empresa_id == empresa_id_user)
        else:
            # Se não tiver empresa_id, não retorna nada (segurança)
            query = query.filter(Contribuicao.id == None)
    
    # Filtrar por campanha/evento
    if campanha_evento_id is not None:
        query = query.filter(Contribuicao.campanha_evento_id == campanha_evento_id)
    
    resultados = query.group_by(CategoriaContribuicao.nome).all()
    
    dados = [
        GraficoCategoriaItem(
            categoria=row.categoria,
            valor=Decimal(str(row.valor or 0)),
            quantidade=int(row.quantidade or 0)
        )
        for row in resultados if row.categoria is not None
    ]
    
    return GraficoCategoria(dados=dados)


@router.get("/graficos/status", response_model=GraficoStatus)
def obter_grafico_status(
    data_inicio: Optional[date] = None,
    data_fim: Optional[date] = None,
    classe_ids: Optional[List[int]] = Query(None, description="Filtrar por classes de usuários (lista de IDs). Se vazio ou None, retorna todos"),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    campanha_evento_id: Optional[int] = Query(None, description="ID da campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter dados para gráfico por status"""
    is_master = (
        getattr(current_user, 'is_master', False) or 
        (hasattr(current_user, 'tipo_usuario') and str(current_user.tipo_usuario).lower() == "master") or
        (hasattr(current_user, 'tipo_usuario_str') and str(current_user.tipo_usuario_str).lower() == "master")
    )
    empresa_efetiva = empresa_id_master_ou_parametro(db, current_user, empresa_id)

    # Determinar se deve filtrar apenas pelo usuário logado
    # Se não passar empresa_id nem classe_ids, E o usuário for comum, assume que é "Meu Dashboard"
    # Se não passar empresa_id nem classe_ids, E o usuário for admin/gerente/master, assume que é "Dashboard Administrativo"
    pode_ver_todas = pode_ver_todas_contribuicoes(current_user) or is_master
    filtrar_apenas_usuario_logado = (empresa_efetiva is None and (not classe_ids or len(classe_ids) == 0) and not pode_ver_todas)
    
    query = db.query(
        Contribuicao.status,
        func.count(Contribuicao.id).label('quantidade'),
        func.sum(Contribuicao.valor).label('valor')
    )
    
    # Filtrar por período
    if data_inicio:
        query = query.filter(Contribuicao.data_pagamento >= data_inicio)
    if data_fim:
        query = query.filter(Contribuicao.data_pagamento <= data_fim)
    
    # Filtro por classes de usuários
    if classe_ids and len(classe_ids) > 0:
        query = query.join(Usuario, Contribuicao.usuario_id == Usuario.id).filter(
            Usuario.classe_id.in_(classe_ids)
        )
    
    # Filtrar por empresa e usuário
    if filtrar_apenas_usuario_logado:
        # "Meu Dashboard": sempre filtrar pelo usuário logado e pela empresa dele
        query = query.filter(Contribuicao.usuario_id == current_user.id)
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            # Filtrar apenas contribuições da empresa do usuário
            query = query.filter(Contribuicao.empresa_id == empresa_id_user)
    elif is_master:
        if empresa_efetiva is not None:
            query = query.filter(Contribuicao.empresa_id == int(empresa_efetiva))
    else:
        # Admin/gerente vê todas as contribuições da sua empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            query = query.filter(Contribuicao.empresa_id == empresa_id_user)
        else:
            # Se não tiver empresa_id, não retorna nada (segurança)
            query = query.filter(Contribuicao.id == None)
    
    # Filtrar por campanha/evento
    if campanha_evento_id is not None:
        query = query.filter(Contribuicao.campanha_evento_id == campanha_evento_id)
    
    resultados = query.group_by(Contribuicao.status).all()
    
    status_pt = {
        StatusContribuicao.PENDENTE.value: "Pendente",
        StatusContribuicao.APROVADO.value: "Aprovado",
        StatusContribuicao.REPROVADO.value: "Reprovado"
    }
    
    dados = [
        GraficoStatusItem(
            status=status_pt.get(row.status, row.status if isinstance(row.status, str) else row.status.value),
            quantidade=int(row.quantidade),
            valor=Decimal(str(row.valor or 0))
        )
        for row in resultados
    ]
    
    return GraficoStatus(dados=dados)

