#!/usr/bin/env python3
"""
Script para testar exatamente o que o endpoint do dashboard faz para rubensbs@gmail.com
"""

import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.usuario import Usuario
from app.models.contribuicao import Contribuicao, StatusContribuicao
from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import func, or_
from app.api.endpoints.dashboard import pode_ver_todas_contribuicoes

def testar_dashboard_rubens():
    """Testa a lógica do dashboard para rubensbs@gmail.com"""
    db = SessionLocal()
    try:
        # Buscar usuário
        usuario = db.query(Usuario).filter(Usuario.email == 'rubensbs@gmail.com').first()
        if not usuario:
            print("❌ Usuário não encontrado")
            return
        
        print(f"👤 Usuário: {usuario.email}")
        print(f"   ID: {usuario.id}")
        print(f"   Empresa ID: {usuario.empresa_id}")
        print(f"   Tipo Usuário: {usuario.tipo_usuario_str}")
        print()
        
        # Simular os parâmetros que o frontend envia (últimos 6 meses)
        from datetime import timedelta
        data_fim = date.today()
        data_inicio = data_fim - timedelta(days=180)  # ~6 meses
        
        print(f"📅 Período sendo usado pelo dashboard:")
        print(f"   Data Início: {data_inicio}")
        print(f"   Data Fim: {data_fim}")
        print()
        
        # Verificar se é master
        is_master = (
            getattr(usuario, 'is_master', False) or 
            (hasattr(usuario, 'tipo_usuario') and str(usuario.tipo_usuario).lower() == "master") or
            (hasattr(usuario, 'tipo_usuario_str') and str(usuario.tipo_usuario_str).lower() == "master")
        )
        print(f"🔑 É Master: {is_master}")
        
        # Verificar pode_ver_todas
        pode_ver_todas = pode_ver_todas_contribuicoes(usuario) or is_master
        print(f"🔑 Pode ver todas: {pode_ver_todas}")
        
        # Determinar se deve filtrar apenas pelo usuário logado
        empresa_id = None  # Frontend não passa empresa_id no "Meu Dashboard"
        classe_ids = []  # Frontend não passa classe_ids no "Meu Dashboard"
        filtrar_apenas_usuario_logado = (empresa_id is None and (not classe_ids or len(classe_ids) == 0) and not pode_ver_todas)
        print(f"🔑 Filtrar apenas usuário logado: {filtrar_apenas_usuario_logado}")
        print()
        
        # Criar query base como no endpoint
        query = db.query(Contribuicao)
        
        # Filtrar por período
        query = query.filter(Contribuicao.data_pagamento >= data_inicio)
        query = query.filter(Contribuicao.data_pagamento <= data_fim)
        
        # Filtrar por empresa e usuário (lógica do "Meu Dashboard")
        if filtrar_apenas_usuario_logado:
            query = query.filter(Contribuicao.usuario_id == usuario.id)
            empresa_id_user = getattr(usuario, 'empresa_id', None)
            if empresa_id_user:
                query = query.filter(Contribuicao.empresa_id == empresa_id_user)
                print(f"✅ Filtro aplicado: usuario_id = {usuario.id} AND empresa_id = {empresa_id_user}")
            else:
                print(f"⚠️  Usuário não tem empresa_id definido!")
        else:
            print(f"⚠️  NÃO está filtrando apenas pelo usuário logado!")
        
        # Buscar todas as contribuições que passaram pelos filtros
        contribs_filtradas = query.all()
        print()
        print(f"📊 Contribuições após aplicar filtros (período + usuário + empresa): {len(contribs_filtradas)}")
        for c in contribs_filtradas:
            print(f"  - ID: {c.id}, Valor: {c.valor}, Status: {c.status}, Data: {c.data_pagamento}, Empresa ID: {c.empresa_id}")
        
        # Calcular totais como no endpoint
        query_aprovado = query.filter(Contribuicao.status == StatusContribuicao.APROVADO.value)
        total_aprovado = query_aprovado.with_entities(
            func.coalesce(func.sum(Contribuicao.valor), Decimal('0'))
        ).scalar() or Decimal('0')
        
        query_pendente = query.filter(Contribuicao.status == StatusContribuicao.PENDENTE.value)
        total_pendente = query_pendente.with_entities(
            func.coalesce(func.sum(Contribuicao.valor), Decimal('0'))
        ).scalar() or Decimal('0')
        
        total_arrecadado = total_aprovado + total_pendente
        quantidade = query.count()
        
        print()
        print(f"💰 Total Aprovado: R$ {float(total_aprovado):.2f}")
        print(f"💰 Total Pendente: R$ {float(total_pendente):.2f}")
        print(f"💰 Total Arrecadado: R$ {float(total_arrecadado):.2f}")
        print(f"📊 Quantidade: {quantidade}")
        print()
        
        # Comparar com TODAS as contribuições do usuário (sem filtro de data)
        todas_contribs = db.query(Contribuicao).filter(
            Contribuicao.usuario_id == usuario.id
        )
        if usuario.empresa_id:
            todas_contribs = todas_contribs.filter(Contribuicao.empresa_id == usuario.empresa_id)
        
        todas = todas_contribs.all()
        total_todas = sum(float(c.valor) for c in todas)
        
        print(f"📊 TODAS as contribuições do usuário (sem filtro de data): {len(todas)}")
        for c in todas:
            print(f"  - ID: {c.id}, Valor: {c.valor}, Status: {c.status}, Data: {c.data_pagamento}, Empresa ID: {c.empresa_id}")
        print(f"💰 Total geral: R$ {total_todas:.2f}")
        print()
        
        # Verificar quais estão fora do período
        fora_periodo = [c for c in todas if c.data_pagamento < data_inicio or c.data_pagamento > data_fim]
        if fora_periodo:
            print(f"⚠️  Contribuições FORA do período de data:")
            for c in fora_periodo:
                print(f"  - ID: {c.id}, Valor: {c.valor}, Data: {c.data_pagamento} (fora de {data_inicio} a {data_fim})")
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    testar_dashboard_rubens()



