from typing import Optional, Literal
from fastapi import APIRouter, Depends, Query, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, extract, or_, and_
from datetime import date, datetime, timedelta
from decimal import Decimal
from collections import defaultdict
import io
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.contribuicao import Contribuicao, StatusContribuicao
from app.models.despesa import Despesa
from app.models.usuario import Usuario
from app.models.categoria_contribuicao import CategoriaContribuicao
from app.models.tipo_despesa import TipoDespesa
from app.models.sindicato import Sindicato
from app.models.campanha_evento import CampanhaEvento
from app.schemas.livro_caixa import (
    LivroCaixaAnalitico,
    LivroCaixaSintetico,
    MovimentacaoAnalitica,
    MovimentacaoSintetica,
    FechamentoDiario,
    FechamentoMensal,
    FechamentoAnual,
    TotalizadorCampanha
)
from app.services.export_service import gerar_csv_livro_caixa, gerar_pdf_livro_caixa

router = APIRouter()


def pode_ver_todas_contribuicoes(usuario: Usuario) -> bool:
    """Verifica se o usuário pode ver todas as contribuições (admin ou gerente)"""
    tipo = usuario.tipo_usuario_str.lower() if usuario.tipo_usuario_str else ""
    return tipo in ["admin", "gerente"]


def pode_ver_despesas(usuario: Usuario) -> bool:
    """Verifica se o usuário pode ver despesas (admin, gerente ou master)"""
    tipo = usuario.tipo_usuario_str.lower() if usuario.tipo_usuario_str else ""
    is_master = (
        getattr(usuario, 'is_master', False) or 
        tipo == "master"
    )
    return is_master or tipo in ["admin", "gerente"]


def calcular_saldo_inicial(db: Session, data_inicio: date, current_user: Usuario) -> Decimal:
    """Calcula o saldo inicial antes da data de início"""
    saldo = Decimal('0')
    
    # Total de contribuições aprovadas antes do período
    query_contrib = db.query(func.coalesce(func.sum(Contribuicao.valor), Decimal('0'))).filter(
        and_(
            Contribuicao.status == StatusContribuicao.APROVADO.value,
            Contribuicao.data_pagamento < data_inicio
        )
    )
    
    if not pode_ver_todas_contribuicoes(current_user):
        query_contrib = query_contrib.filter(Contribuicao.usuario_id == current_user.id)
    
    contribuicoes = query_contrib.scalar() or Decimal('0')
    
    # Total de despesas antes do período (apenas para admin/gerente/master)
    despesas = Decimal('0')
    if pode_ver_despesas(current_user):
        query_despesa_saldo = db.query(func.coalesce(func.sum(Despesa.valor), Decimal('0'))).filter(
            Despesa.data_pagamento < data_inicio
        )
        
        # Filtrar por empresa se não for master
        tipo = current_user.tipo_usuario_str.lower() if current_user.tipo_usuario_str else ""
        is_master = (
            getattr(current_user, 'is_master', False) or 
            tipo == "master"
        )
        if not is_master:
            empresa_id_user = getattr(current_user, 'empresa_id', None)
            if empresa_id_user:
                query_despesa_saldo = query_despesa_saldo.filter(Despesa.empresa_id == empresa_id_user)
        
        despesas = query_despesa_saldo.scalar() or Decimal('0')
    
    saldo = contribuicoes - despesas
    return saldo


@router.get("/analitico", response_model=LivroCaixaAnalitico)
def obter_livro_caixa_analitico(
    data_inicio: date = Query(..., description="Data inicial do período"),
    data_fim: date = Query(..., description="Data final do período"),
    incluir_fechamentos: bool = Query(True, description="Incluir fechamentos diário/mensal/anual"),
    campanha_evento_id: Optional[int] = Query(None, description="Filtrar por campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter livro caixa analítico com todas as movimentações detalhadas"""
    
    # Calcular saldo inicial
    saldo_inicial = calcular_saldo_inicial(db, data_inicio, current_user)
    
    # Buscar contribuições aprovadas no período
    query_contrib = db.query(Contribuicao).options(
        joinedload(Contribuicao.usuario),
        joinedload(Contribuicao.categoria),
        joinedload(Contribuicao.campanha_evento)
    ).filter(
        and_(
            Contribuicao.status == StatusContribuicao.APROVADO.value,
            Contribuicao.data_pagamento >= data_inicio,
            Contribuicao.data_pagamento <= data_fim
        )
    )
    
    if not pode_ver_todas_contribuicoes(current_user):
        query_contrib = query_contrib.filter(Contribuicao.usuario_id == current_user.id)
    
    # Filtrar por campanha/evento se fornecido
    if campanha_evento_id is not None:
        query_contrib = query_contrib.filter(Contribuicao.campanha_evento_id == campanha_evento_id)
    
    contribuicoes = query_contrib.order_by(Contribuicao.data_pagamento, Contribuicao.id).all()
    
    # Buscar despesas no período (apenas para admin/gerente/master)
    despesas = []
    if pode_ver_despesas(current_user):
        query_despesa = db.query(Despesa).options(
            joinedload(Despesa.tipo),
            joinedload(Despesa.lancador),
            joinedload(Despesa.campanha_evento)
        ).filter(
            and_(
                Despesa.data_pagamento >= data_inicio,
                Despesa.data_pagamento <= data_fim
            )
        )
        
        # Filtrar por empresa se não for master
        tipo = current_user.tipo_usuario_str.lower() if current_user.tipo_usuario_str else ""
        is_master = (
            getattr(current_user, 'is_master', False) or 
            tipo == "master"
        )
        if not is_master:
            empresa_id_user = getattr(current_user, 'empresa_id', None)
            if empresa_id_user:
                query_despesa = query_despesa.filter(Despesa.empresa_id == empresa_id_user)
        
        # Filtrar por campanha/evento se fornecido
        if campanha_evento_id is not None:
            query_despesa = query_despesa.filter(Despesa.campanha_evento_id == campanha_evento_id)
        
        despesas = query_despesa.order_by(Despesa.data_pagamento, Despesa.id).all()
    
    # Combinar todas as movimentações
    todas_movimentacoes = []
    
    # Processar contribuições (receitas)
    for contrib in contribuicoes:
        todas_movimentacoes.append({
            'data': contrib.data_pagamento,
            'tipo': 'receita',
            'descricao': f"Contribuição - {contrib.categoria.nome if contrib.categoria else 'Sem categoria'}",
            'documento': f"#{contrib.id}",
            'entrada': contrib.valor,
            'saida': None,
            'referencia_id': contrib.id,
            'categoria': contrib.categoria.nome if contrib.categoria else None,
            'ordem': 1  # Receitas primeiro no mesmo dia
        })
    
    # Processar despesas
    for despesa in despesas:
        todas_movimentacoes.append({
            'data': despesa.data_pagamento,
            'tipo': 'despesa',
            'descricao': despesa.descricao or (despesa.tipo.nome if despesa.tipo else "Despesa"),
            'documento': f"#{despesa.id}",
            'entrada': None,
            'saida': despesa.valor,
            'referencia_id': despesa.id,
            'categoria': despesa.tipo.nome if despesa.tipo else None,
            'ordem': 2  # Despesas depois no mesmo dia
        })
    
    # Ordenar por data, tipo (receita primeiro) e ID
    todas_movimentacoes.sort(key=lambda x: (x['data'], x['ordem'], x['referencia_id'] or 0))
    
    # Criar movimentações e calcular saldo acumulado
    movimentacoes = []
    saldo_acumulado = saldo_inicial
    saldo_por_data = {}  # Armazena o saldo final de cada dia
    
    for mov_raw in todas_movimentacoes:
        if mov_raw['entrada']:
            saldo_acumulado += mov_raw['entrada']
        if mov_raw['saida']:
            saldo_acumulado -= mov_raw['saida']
        
        # Atualizar saldo final do dia
        saldo_por_data[mov_raw['data']] = saldo_acumulado
        
        movimentacoes.append(MovimentacaoAnalitica(
            data=mov_raw['data'],
            tipo=mov_raw['tipo'],
            descricao=mov_raw['descricao'],
            documento=mov_raw['documento'],
            entrada=mov_raw['entrada'],
            saida=mov_raw['saida'],
            saldo_diario=saldo_acumulado,  # Saldo após esta movimentação
            referencia_id=mov_raw['referencia_id'],
            categoria=mov_raw['categoria']
        ))
    
    # Atualizar saldo diário para mostrar o saldo final de cada dia em todas as movimentações do dia
    for mov in movimentacoes:
        mov.saldo_diario = saldo_por_data.get(mov.data, saldo_inicial)
    
    # Calcular totais
    total_entradas = sum(m.entrada or Decimal('0') for m in movimentacoes)
    total_saidas = sum(m.saida or Decimal('0') for m in movimentacoes)
    saldo_final = saldo_inicial + total_entradas - total_saidas
    
    # Calcular fechamentos
    fechamento_diario = []
    fechamento_mensal = []
    fechamento_anual = []
    
    if incluir_fechamentos:
        # Fechamento diário
        movimentacoes_por_data = defaultdict(lambda: {'entradas': Decimal('0'), 'saidas': Decimal('0'), 'count': 0})
        
        for mov in movimentacoes:
            movimentacoes_por_data[mov.data]['entradas'] += mov.entrada or Decimal('0')
            movimentacoes_por_data[mov.data]['saidas'] += mov.saida or Decimal('0')
            movimentacoes_por_data[mov.data]['count'] += 1
        
        # Ordenar datas
        datas_ordenadas = sorted(movimentacoes_por_data.keys())
        saldo_diario_atual = saldo_inicial
        
        for data_atual in datas_ordenadas:
            movs = movimentacoes_por_data[data_atual]
            saldo_diario_atual += movs['entradas'] - movs['saidas']
            
            fechamento_diario.append(FechamentoDiario(
                data=data_atual,
                saldo_inicial=saldo_diario_atual - movs['entradas'] + movs['saidas'],
                total_entradas=movs['entradas'],
                total_saidas=movs['saidas'],
                saldo_final=saldo_diario_atual,
                quantidade_movimentacoes=movs['count']
            ))
        
        # Fechamento mensal
        movimentacoes_por_mes = defaultdict(lambda: {'entradas': Decimal('0'), 'saidas': Decimal('0'), 'count': 0, 'mes': None, 'ano': None})
        
        for mov in movimentacoes:
            mes_ano = (mov.data.year, mov.data.month)
            movimentacoes_por_mes[mes_ano]['entradas'] += mov.entrada or Decimal('0')
            movimentacoes_por_mes[mes_ano]['saidas'] += mov.saida or Decimal('0')
            movimentacoes_por_mes[mes_ano]['count'] += 1
            movimentacoes_por_mes[mes_ano]['ano'] = mov.data.year
            movimentacoes_por_mes[mes_ano]['mes'] = mov.data.month
        
        # Calcular saldo inicial de cada mês
        meses_ordenados = sorted(movimentacoes_por_mes.keys())
        saldo_mensal_atual = saldo_inicial
        
        for mes_ano in meses_ordenados:
            ano, mes = mes_ano
            movs = movimentacoes_por_mes[mes_ano]
            
            # Calcular saldo inicial do mês (saldo anterior ao primeiro dia do mês)
            if mes == 1:
                saldo_inicial_mes = calcular_saldo_inicial(db, date(ano, 1, 1), current_user)
            else:
                saldo_inicial_mes = calcular_saldo_inicial(db, date(ano, mes, 1), current_user)
            
            # Adicionar movimentações de meses anteriores do mesmo ano
            for mes_anterior in meses_ordenados:
                if mes_anterior[0] == ano and mes_anterior[1] < mes:
                    saldo_inicial_mes += movimentacoes_por_mes[mes_anterior]['entradas'] - movimentacoes_por_mes[mes_anterior]['saidas']
            
            saldo_final_mes = saldo_inicial_mes + movs['entradas'] - movs['saidas']
            
            fechamento_mensal.append(FechamentoMensal(
                mes=f"{mes:02d}/{ano}",
                saldo_inicial=saldo_inicial_mes,
                total_entradas=movs['entradas'],
                total_saidas=movs['saidas'],
                saldo_final=saldo_final_mes,
                quantidade_movimentacoes=movs['count']
            ))
        
        # Fechamento anual
        movimentacoes_por_ano = defaultdict(lambda: {'entradas': Decimal('0'), 'saidas': Decimal('0'), 'count': 0})
        
        for mov in movimentacoes:
            ano = mov.data.year
            movimentacoes_por_ano[ano]['entradas'] += mov.entrada or Decimal('0')
            movimentacoes_por_ano[ano]['saidas'] += mov.saida or Decimal('0')
            movimentacoes_por_ano[ano]['count'] += 1
        
        anos_ordenados = sorted(movimentacoes_por_ano.keys())
        
        for ano in anos_ordenados:
            movs = movimentacoes_por_ano[ano]
            saldo_inicial_ano = calcular_saldo_inicial(db, date(ano, 1, 1), current_user)
            saldo_final_ano = saldo_inicial_ano + movs['entradas'] - movs['saidas']
            
            fechamento_anual.append(FechamentoAnual(
                ano=ano,
                saldo_inicial=saldo_inicial_ano,
                total_entradas=movs['entradas'],
                total_saidas=movs['saidas'],
                saldo_final=saldo_final_ano,
                quantidade_movimentacoes=movs['count']
            ))
    
    # Calcular totalizadores por campanha/evento
    totalizadores_por_campanha = []
    campanhas_dict = defaultdict(lambda: {
        'entradas': Decimal('0'),
        'saidas': Decimal('0'),
        'qtd_entradas': 0,
        'qtd_saidas': 0,
        'nome': None
    })
    
    # Processar contribuições (entradas)
    for contrib in contribuicoes:
        campanha_id = contrib.campanha_evento_id
        campanha_nome = contrib.campanha_evento.nome if contrib.campanha_evento else None
        if campanha_id:
            campanhas_dict[campanha_id]['entradas'] += contrib.valor
            campanhas_dict[campanha_id]['qtd_entradas'] += 1
            if not campanhas_dict[campanha_id]['nome']:
                campanhas_dict[campanha_id]['nome'] = campanha_nome or f"Campanha {campanha_id}"
        else:
            # Sem campanha
            campanhas_dict[None]['entradas'] += contrib.valor
            campanhas_dict[None]['qtd_entradas'] += 1
            if not campanhas_dict[None]['nome']:
                campanhas_dict[None]['nome'] = "Sem Campanha"
    
    # Processar despesas (saídas)
    for despesa in despesas:
        campanha_id = despesa.campanha_evento_id
        campanha_nome = despesa.campanha_evento.nome if despesa.campanha_evento else None
        if campanha_id:
            campanhas_dict[campanha_id]['saidas'] += despesa.valor
            campanhas_dict[campanha_id]['qtd_saidas'] += 1
            if not campanhas_dict[campanha_id]['nome']:
                campanhas_dict[campanha_id]['nome'] = campanha_nome or f"Campanha {campanha_id}"
        else:
            # Sem campanha
            campanhas_dict[None]['saidas'] += despesa.valor
            campanhas_dict[None]['qtd_saidas'] += 1
            if not campanhas_dict[None]['nome']:
                campanhas_dict[None]['nome'] = "Sem Campanha"
    
    # Criar lista de totalizadores
    for campanha_id, dados in campanhas_dict.items():
        saldo_campanha = dados['entradas'] - dados['saidas']
        totalizadores_por_campanha.append(TotalizadorCampanha(
            campanha_id=campanha_id,
            campanha_nome=dados['nome'],
            total_entradas=dados['entradas'],
            total_saidas=dados['saidas'],
            saldo=saldo_campanha,
            quantidade_entradas=dados['qtd_entradas'],
            quantidade_saidas=dados['qtd_saidas']
        ))
    
    # Ordenar por nome da campanha
    totalizadores_por_campanha.sort(key=lambda x: x.campanha_nome or "")
    
    return LivroCaixaAnalitico(
        periodo_inicio=data_inicio,
        periodo_fim=data_fim,
        saldo_inicial=saldo_inicial,
        movimentacoes=movimentacoes,
        saldo_final=saldo_final,
        total_entradas=total_entradas,
        total_saidas=total_saidas,
        fechamento_diario=fechamento_diario if incluir_fechamentos else None,
        fechamento_mensal=fechamento_mensal if incluir_fechamentos else None,
        fechamento_anual=fechamento_anual if incluir_fechamentos else None,
        totalizadores_por_campanha=totalizadores_por_campanha if totalizadores_por_campanha else None
    )


@router.get("/sintetico", response_model=LivroCaixaSintetico)
def obter_livro_caixa_sintetico(
    data_inicio: date = Query(..., description="Data inicial do período"),
    data_fim: date = Query(..., description="Data final do período"),
    incluir_fechamentos: bool = Query(True, description="Incluir fechamentos diário/mensal/anual"),
    campanha_evento_id: Optional[int] = Query(None, description="Filtrar por campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter livro caixa sintético com movimentações agrupadas por data"""
    
    # Calcular saldo inicial
    saldo_inicial = calcular_saldo_inicial(db, data_inicio, current_user)
    
    # Buscar contribuições aprovadas no período
    query_contrib = db.query(
        Contribuicao.data_pagamento,
        func.sum(Contribuicao.valor).label('total'),
        func.count(Contribuicao.id).label('quantidade')
    ).filter(
        and_(
            Contribuicao.status == StatusContribuicao.APROVADO.value,
            Contribuicao.data_pagamento >= data_inicio,
            Contribuicao.data_pagamento <= data_fim
        )
    )
    
    if not pode_ver_todas_contribuicoes(current_user):
        query_contrib = query_contrib.filter(Contribuicao.usuario_id == current_user.id)
    
    # Filtrar por campanha/evento se fornecido
    if campanha_evento_id is not None:
        query_contrib = query_contrib.filter(Contribuicao.campanha_evento_id == campanha_evento_id)
    
    contribuicoes_agrupadas = query_contrib.group_by(Contribuicao.data_pagamento).all()
    
    # Buscar despesas no período (apenas para admin/gerente)
    despesas_agrupadas = []
    if pode_ver_todas_contribuicoes(current_user):
        query_despesa = db.query(
            Despesa.data_pagamento,
            func.sum(Despesa.valor).label('total'),
            func.count(Despesa.id).label('quantidade')
        ).filter(
            and_(
                Despesa.data_pagamento >= data_inicio,
                Despesa.data_pagamento <= data_fim
            )
        )
        
        # Filtrar por campanha/evento se fornecido
        if campanha_evento_id is not None:
            query_despesa = query_despesa.filter(Despesa.campanha_evento_id == campanha_evento_id)
        
        despesas_agrupadas = query_despesa.group_by(Despesa.data_pagamento).all()
    
    # Combinar e agrupar por data
    movimentacoes_por_data = defaultdict(lambda: {
        'entradas': Decimal('0'),
        'saidas': Decimal('0'),
        'qtd_entradas': 0,
        'qtd_saidas': 0
    })
    
    for contrib in contribuicoes_agrupadas:
        movimentacoes_por_data[contrib.data_pagamento]['entradas'] += contrib.total or Decimal('0')
        movimentacoes_por_data[contrib.data_pagamento]['qtd_entradas'] += contrib.quantidade or 0
    
    for despesa in despesas_agrupadas:
        movimentacoes_por_data[despesa.data_pagamento]['saidas'] += despesa.total or Decimal('0')
        movimentacoes_por_data[despesa.data_pagamento]['qtd_saidas'] += despesa.quantidade or 0
    
    # Criar movimentações sintéticas ordenadas por data
    movimentacoes = []
    saldo_acumulado = saldo_inicial
    
    for data_atual in sorted(movimentacoes_por_data.keys()):
        movs = movimentacoes_por_data[data_atual]
        saldo_acumulado += movs['entradas'] - movs['saidas']
        
        movimentacoes.append(MovimentacaoSintetica(
            data=data_atual,
            total_entradas=movs['entradas'],
            total_saidas=movs['saidas'],
            saldo_diario=saldo_acumulado,
            quantidade_entradas=movs['qtd_entradas'],
            quantidade_saidas=movs['qtd_saidas']
        ))
    
    # Calcular totais
    total_entradas = sum(m.total_entradas for m in movimentacoes)
    total_saidas = sum(m.total_saidas for m in movimentacoes)
    saldo_final = saldo_inicial + total_entradas - total_saidas
    
    # Calcular fechamentos (mesmo código do analítico)
    fechamento_diario = []
    fechamento_mensal = []
    fechamento_anual = []
    
    if incluir_fechamentos:
        # Fechamento diário
        for mov in movimentacoes:
            saldo_inicial_dia = mov.saldo_diario - mov.total_entradas + mov.total_saidas
            
            fechamento_diario.append(FechamentoDiario(
                data=mov.data,
                saldo_inicial=saldo_inicial_dia,
                total_entradas=mov.total_entradas,
                total_saidas=mov.total_saidas,
                saldo_final=mov.saldo_diario,
                quantidade_movimentacoes=mov.quantidade_entradas + mov.quantidade_saidas
            ))
        
        # Fechamento mensal
        movimentacoes_por_mes = defaultdict(lambda: {'entradas': Decimal('0'), 'saidas': Decimal('0'), 'count': 0, 'mes': None, 'ano': None})
        
        for mov in movimentacoes:
            mes_ano = (mov.data.year, mov.data.month)
            movimentacoes_por_mes[mes_ano]['entradas'] += mov.total_entradas
            movimentacoes_por_mes[mes_ano]['saidas'] += mov.total_saidas
            movimentacoes_por_mes[mes_ano]['count'] += mov.quantidade_entradas + mov.quantidade_saidas
            movimentacoes_por_mes[mes_ano]['ano'] = mov.data.year
            movimentacoes_por_mes[mes_ano]['mes'] = mov.data.month
        
        meses_ordenados = sorted(movimentacoes_por_mes.keys())
        
        for mes_ano in meses_ordenados:
            ano, mes = mes_ano
            movs = movimentacoes_por_mes[mes_ano]
            
            saldo_inicial_mes = calcular_saldo_inicial(db, date(ano, mes, 1), current_user)
            
            for mes_anterior in meses_ordenados:
                if mes_anterior[0] == ano and mes_anterior[1] < mes:
                    saldo_inicial_mes += movimentacoes_por_mes[mes_anterior]['entradas'] - movimentacoes_por_mes[mes_anterior]['saidas']
            
            saldo_final_mes = saldo_inicial_mes + movs['entradas'] - movs['saidas']
            
            fechamento_mensal.append(FechamentoMensal(
                mes=f"{mes:02d}/{ano}",
                saldo_inicial=saldo_inicial_mes,
                total_entradas=movs['entradas'],
                total_saidas=movs['saidas'],
                saldo_final=saldo_final_mes,
                quantidade_movimentacoes=movs['count']
            ))
        
        # Fechamento anual
        movimentacoes_por_ano = defaultdict(lambda: {'entradas': Decimal('0'), 'saidas': Decimal('0'), 'count': 0})
        
        for mov in movimentacoes:
            ano = mov.data.year
            movimentacoes_por_ano[ano]['entradas'] += mov.total_entradas
            movimentacoes_por_ano[ano]['saidas'] += mov.total_saidas
            movimentacoes_por_ano[ano]['count'] += mov.quantidade_entradas + mov.quantidade_saidas
        
        anos_ordenados = sorted(movimentacoes_por_ano.keys())
        
        for ano in anos_ordenados:
            movs = movimentacoes_por_ano[ano]
            saldo_inicial_ano = calcular_saldo_inicial(db, date(ano, 1, 1), current_user)
            saldo_final_ano = saldo_inicial_ano + movs['entradas'] - movs['saidas']
            
            fechamento_anual.append(FechamentoAnual(
                ano=ano,
                saldo_inicial=saldo_inicial_ano,
                total_entradas=movs['entradas'],
                total_saidas=movs['saidas'],
                saldo_final=saldo_final_ano,
                quantidade_movimentacoes=movs['count']
            ))
    
    # Calcular totalizadores por campanha/evento
    totalizadores_por_campanha = []
    campanhas_dict = defaultdict(lambda: {
        'entradas': Decimal('0'),
        'saidas': Decimal('0'),
        'qtd_entradas': 0,
        'qtd_saidas': 0,
        'nome': None
    })
    
    # Buscar contribuições para calcular totalizadores
    query_contrib_tot = db.query(
        Contribuicao.campanha_evento_id,
        func.sum(Contribuicao.valor).label('total'),
        func.count(Contribuicao.id).label('quantidade')
    ).filter(
        and_(
            Contribuicao.status == StatusContribuicao.APROVADO.value,
            Contribuicao.data_pagamento >= data_inicio,
            Contribuicao.data_pagamento <= data_fim
        )
    )
    
    if not pode_ver_todas_contribuicoes(current_user):
        query_contrib_tot = query_contrib_tot.filter(Contribuicao.usuario_id == current_user.id)
    
    if campanha_evento_id is not None:
        query_contrib_tot = query_contrib_tot.filter(Contribuicao.campanha_evento_id == campanha_evento_id)
    
    contribuicoes_tot = query_contrib_tot.group_by(Contribuicao.campanha_evento_id).all()
    
    for contrib_tot in contribuicoes_tot:
        campanha_id = contrib_tot.campanha_evento_id
        if campanha_id:
            campanha = db.query(CampanhaEvento).filter(CampanhaEvento.id == campanha_id).first()
            campanha_nome = campanha.nome if campanha else f"Campanha {campanha_id}"
        else:
            campanha_nome = "Sem Campanha"
        
        campanhas_dict[campanha_id]['entradas'] += contrib_tot.total or Decimal('0')
        campanhas_dict[campanha_id]['qtd_entradas'] += contrib_tot.quantidade or 0
        if not campanhas_dict[campanha_id]['nome']:
            campanhas_dict[campanha_id]['nome'] = campanha_nome
    
    # Buscar despesas para calcular totalizadores (apenas para admin/gerente/master)
    if pode_ver_despesas(current_user):
        query_despesa_tot = db.query(
            Despesa.campanha_evento_id,
            func.sum(Despesa.valor).label('total'),
            func.count(Despesa.id).label('quantidade')
        ).filter(
            and_(
                Despesa.data_pagamento >= data_inicio,
                Despesa.data_pagamento <= data_fim
            )
        )
        
        # Filtrar por empresa se não for master
        tipo = current_user.tipo_usuario_str.lower() if current_user.tipo_usuario_str else ""
        is_master = (
            getattr(current_user, 'is_master', False) or 
            tipo == "master"
        )
        if not is_master:
            empresa_id_user = getattr(current_user, 'empresa_id', None)
            if empresa_id_user:
                query_despesa_tot = query_despesa_tot.filter(Despesa.empresa_id == empresa_id_user)
        
        if campanha_evento_id is not None:
            query_despesa_tot = query_despesa_tot.filter(Despesa.campanha_evento_id == campanha_evento_id)
        
        despesas_tot = query_despesa_tot.group_by(Despesa.campanha_evento_id).all()
        
        for despesa_tot in despesas_tot:
            campanha_id = despesa_tot.campanha_evento_id
            if campanha_id:
                campanha = db.query(CampanhaEvento).filter(CampanhaEvento.id == campanha_id).first()
                campanha_nome = campanha.nome if campanha else f"Campanha {campanha_id}"
            else:
                campanha_nome = "Sem Campanha"
            
            campanhas_dict[campanha_id]['saidas'] += despesa_tot.total or Decimal('0')
            campanhas_dict[campanha_id]['qtd_saidas'] += despesa_tot.quantidade or 0
            if not campanhas_dict[campanha_id]['nome']:
                campanhas_dict[campanha_id]['nome'] = campanha_nome
    
    # Criar lista de totalizadores
    for campanha_id, dados in campanhas_dict.items():
        saldo_campanha = dados['entradas'] - dados['saidas']
        totalizadores_por_campanha.append(TotalizadorCampanha(
            campanha_id=campanha_id,
            campanha_nome=dados['nome'],
            total_entradas=dados['entradas'],
            total_saidas=dados['saidas'],
            saldo=saldo_campanha,
            quantidade_entradas=dados['qtd_entradas'],
            quantidade_saidas=dados['qtd_saidas']
        ))
    
    # Ordenar por nome da campanha
    totalizadores_por_campanha.sort(key=lambda x: x.campanha_nome or "")
    
    return LivroCaixaSintetico(
        periodo_inicio=data_inicio,
        periodo_fim=data_fim,
        saldo_inicial=saldo_inicial,
        movimentacoes=movimentacoes,
        saldo_final=saldo_final,
        total_entradas=total_entradas,
        total_saidas=total_saidas,
        fechamento_diario=fechamento_diario if incluir_fechamentos else None,
        fechamento_mensal=fechamento_mensal if incluir_fechamentos else None,
        fechamento_anual=fechamento_anual if incluir_fechamentos else None,
        totalizadores_por_campanha=totalizadores_por_campanha if totalizadores_por_campanha else None
    )


@router.get("/exportar/csv")
def exportar_livro_caixa_csv(
    data_inicio: date = Query(..., description="Data inicial do período"),
    data_fim: date = Query(..., description="Data final do período"),
    tipo: str = Query("analitico", description="Tipo de visualização: analitico ou sintetico"),
    campanha_evento_id: Optional[int] = Query(None, description="Filtrar por campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Exportar livro caixa em formato CSV"""
    
    # Obter dados do livro caixa
    if tipo == "analitico":
        livro_caixa = obter_livro_caixa_analitico(
            data_inicio=data_inicio,
            data_fim=data_fim,
            incluir_fechamentos=True,
            campanha_evento_id=campanha_evento_id,
            db=db,
            current_user=current_user
        )
        tipo_export = "analitico"
    else:
        livro_caixa = obter_livro_caixa_sintetico(
            data_inicio=data_inicio,
            data_fim=data_fim,
            incluir_fechamentos=True,
            campanha_evento_id=campanha_evento_id,
            db=db,
            current_user=current_user
        )
        tipo_export = "sintetico"
    
    # Obter nome da empresa
    empresa = db.query(Sindicato).first()
    empresa_nome = empresa.nome_fantasia if empresa else None
    
    # Converter para dicionário
    dados_dict = livro_caixa.dict()
    
    # Gerar CSV
    csv_output = gerar_csv_livro_caixa(dados_dict, tipo_export, empresa_nome)
    
    # Nome do arquivo
    nome_arquivo = f"livro_caixa_{data_inicio}_{data_fim}_{tipo}.csv"
    
    # Retornar como streaming response
    def iter_csv():
        csv_output.seek(0)
        yield csv_output.read()
        csv_output.close()
    
    return StreamingResponse(
        iter_csv(),
        media_type="text/csv; charset=utf-8-sig",
        headers={
            "Content-Disposition": f"attachment; filename={nome_arquivo}"
        }
    )


@router.get("/exportar/pdf")
def exportar_livro_caixa_pdf(
    data_inicio: date = Query(..., description="Data inicial do período"),
    data_fim: date = Query(..., description="Data final do período"),
    tipo: str = Query("analitico", description="Tipo de visualização: analitico ou sintetico"),
    campanha_evento_id: Optional[int] = Query(None, description="Filtrar por campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Exportar livro caixa em formato PDF"""
    
    # Obter dados do livro caixa
    if tipo == "analitico":
        livro_caixa = obter_livro_caixa_analitico(
            data_inicio=data_inicio,
            data_fim=data_fim,
            incluir_fechamentos=True,
            campanha_evento_id=campanha_evento_id,
            db=db,
            current_user=current_user
        )
        tipo_export = "analitico"
    else:
        livro_caixa = obter_livro_caixa_sintetico(
            data_inicio=data_inicio,
            data_fim=data_fim,
            incluir_fechamentos=True,
            campanha_evento_id=campanha_evento_id,
            db=db,
            current_user=current_user
        )
        tipo_export = "sintetico"
    
    # Obter nome da empresa
    empresa = db.query(Sindicato).first()
    empresa_nome = empresa.nome_fantasia if empresa else None
    
    # Converter para dicionário
    dados_dict = livro_caixa.dict()
    
    # Gerar PDF
    try:
        pdf_buffer = gerar_pdf_livro_caixa(dados_dict, tipo_export, empresa_nome)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar PDF: {str(e)}"
        )
    
    # Nome do arquivo
    nome_arquivo = f"livro_caixa_{data_inicio}_{data_fim}_{tipo}.pdf"
    
    # Retornar como streaming response
    def iter_pdf():
        pdf_buffer.seek(0)
        yield pdf_buffer.read()
        pdf_buffer.close()
    
    return StreamingResponse(
        iter_pdf(),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename={nome_arquivo}"
        }
    )

