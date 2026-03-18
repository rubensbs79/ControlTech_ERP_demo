#!/usr/bin/env python3
"""
Script para atualizar contribuições com empresa_id NULL para empresa_id = 1
"""

import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.contribuicao import Contribuicao
from sqlalchemy import update

def atualizar_empresa_id_null():
    """Atualiza todas as contribuições com empresa_id NULL para empresa_id = 1"""
    db = SessionLocal()
    try:
        # Contar quantas contribuições têm empresa_id NULL
        count_before = db.query(Contribuicao).filter(Contribuicao.empresa_id.is_(None)).count()
        print(f"📊 Contribuições com empresa_id NULL antes da atualização: {count_before}")
        
        if count_before == 0:
            print("✅ Nenhuma contribuição com empresa_id NULL encontrada. Nada a fazer.")
            return
        
        # Atualizar todas as contribuições com empresa_id NULL para empresa_id = 1
        stmt = update(Contribuicao).where(
            Contribuicao.empresa_id.is_(None)
        ).values(empresa_id=1)
        
        result = db.execute(stmt)
        db.commit()
        
        updated_count = result.rowcount
        print(f"✅ Atualizadas {updated_count} contribuições: empresa_id NULL -> empresa_id = 1")
        
        # Verificar se ainda há contribuições com empresa_id NULL
        count_after = db.query(Contribuicao).filter(Contribuicao.empresa_id.is_(None)).count()
        if count_after == 0:
            print("✅ Todas as contribuições agora têm empresa_id definido!")
        else:
            print(f"⚠️  Ainda existem {count_after} contribuições com empresa_id NULL")
            
    except Exception as e:
        db.rollback()
        print(f"❌ Erro ao atualizar: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("🔄 Iniciando atualização de empresa_id para contribuições...")
    atualizar_empresa_id_null()
    print("✅ Concluído!")



