#!/usr/bin/env python3
"""
Script para debugar o dashboard do usuário rubensbs@gmail.com
"""

import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.usuario import Usuario
from app.models.contribuicao import Contribuicao, StatusContribuicao
from datetime import date
from sqlalchemy import func

def debug_dashboard_rubens():
    """Debugar dashboard do usuário rubensbs@gmail.com"""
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
        
        # Buscar TODAS as contribuições do usuário
        all_contribs = db.query(Contribuicao).filter(
            Contribuicao.usuario_id == usuario.id
        ).all()
        
        print(f"📊 Total de contribuições do usuário: {len(all_contribs)}")
        print()
        
        total_geral = 0
        for c in all_contribs:
            total_geral += float(c.valor)
            print(f"  - ID: {c.id}, Valor: {c.valor}, Status: {c.status}, Data: {c.data_pagamento}, Empresa ID: {c.empresa_id}")
        
        print(f"\n💰 Total geral (todas): R$ {total_geral:.2f}")
        print()
        
        # Buscar contribuições aprovadas
        aprovadas = db.query(Contribuicao).filter(
            Contribuicao.usuario_id == usuario.id,
            Contribuicao.status == StatusContribuicao.APROVADO.value
        ).all()
        
        total_aprovado = sum(float(c.valor) for c in aprovadas)
        print(f"✅ Contribuições APROVADAS: {len(aprovadas)}")
        for c in aprovadas:
            print(f"  - ID: {c.id}, Valor: {c.valor}, Data: {c.data_pagamento}, Empresa ID: {c.empresa_id}")
        print(f"💰 Total aprovado: R$ {total_aprovado:.2f}")
        print()
        
        # Buscar contribuições pendentes
        pendentes = db.query(Contribuicao).filter(
            Contribuicao.usuario_id == usuario.id,
            Contribuicao.status == StatusContribuicao.PENDENTE.value
        ).all()
        
        total_pendente = sum(float(c.valor) for c in pendentes)
        print(f"⏳ Contribuições PENDENTES: {len(pendentes)}")
        for c in pendentes:
            print(f"  - ID: {c.id}, Valor: {c.valor}, Data: {c.data_pagamento}, Empresa ID: {c.empresa_id}")
        print(f"💰 Total pendente: R$ {total_pendente:.2f}")
        print()
        
        # Verificar filtro por empresa_id
        if usuario.empresa_id:
            contribs_empresa = db.query(Contribuicao).filter(
                Contribuicao.usuario_id == usuario.id,
                Contribuicao.empresa_id == usuario.empresa_id
            ).all()
            
            total_empresa = sum(float(c.valor) for c in contribs_empresa)
            print(f"🏢 Contribuições da empresa {usuario.empresa_id}: {len(contribs_empresa)}")
            for c in contribs_empresa:
                print(f"  - ID: {c.id}, Valor: {c.valor}, Status: {c.status}, Data: {c.data_pagamento}")
            print(f"💰 Total empresa {usuario.empresa_id}: R$ {total_empresa:.2f}")
            print()
            
            # Verificar contribuições aprovadas da empresa
            aprovadas_empresa = db.query(Contribuicao).filter(
                Contribuicao.usuario_id == usuario.id,
                Contribuicao.empresa_id == usuario.empresa_id,
                Contribuicao.status == StatusContribuicao.APROVADO.value
            ).all()
            
            total_aprovado_empresa = sum(float(c.valor) for c in aprovadas_empresa)
            print(f"✅ Aprovadas da empresa {usuario.empresa_id}: {len(aprovadas_empresa)}")
            print(f"💰 Total aprovado empresa: R$ {total_aprovado_empresa:.2f}")
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    debug_dashboard_rubens()



