#!/usr/bin/env python3
"""
Script para executar: UPDATE contribuicoes SET empresa_id = 1 WHERE empresa_id IS NULL;
"""

import sys
sys.path.insert(0, '.')

from app.core.database import engine
from sqlalchemy import text

def executar_update():
    """Executa o UPDATE para definir empresa_id = 1 onde está NULL"""
    try:
        with engine.connect() as conn:
            # Executar o UPDATE
            result = conn.execute(text("UPDATE contribuicoes SET empresa_id = 1 WHERE empresa_id IS NULL"))
            conn.commit()
            
            rows_affected = result.rowcount
            print(f"✅ Atualizadas {rows_affected} contribuições: empresa_id NULL -> empresa_id = 1")
            
            # Verificar quantas contribuições ainda têm empresa_id NULL
            result_check = conn.execute(text("SELECT COUNT(*) as total FROM contribuicoes WHERE empresa_id IS NULL"))
            still_null = result_check.fetchone()[0]
            
            if still_null == 0:
                print("✅ Todas as contribuições agora têm empresa_id definido!")
            else:
                print(f"⚠️  Ainda existem {still_null} contribuições com empresa_id NULL")
                
            return rows_affected
            
    except Exception as e:
        print(f"❌ Erro ao executar UPDATE: {e}")
        print("\n💡 Para executar manualmente no MySQL:")
        print("   mysql -h 172.16.98.8 -u root -p sindicato_db")
        print("   UPDATE contribuicoes SET empresa_id = 1 WHERE empresa_id IS NULL;")
        raise

if __name__ == "__main__":
    print("🔄 Executando: UPDATE contribuicoes SET empresa_id = 1 WHERE empresa_id IS NULL;")
    print()
    executar_update()
    print("✅ Concluído!")



