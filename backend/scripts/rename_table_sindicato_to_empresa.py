#!/usr/bin/env python3
"""
Script para renomear a tabela sindicato para empresa no banco de dados
"""
from sqlalchemy import text, inspect
from app.core.database import SessionLocal, engine

def rename_table():
    db = SessionLocal()
    try:
        print("🔧 Renomeando tabela sindicato para empresa...")
        
        # Verificar se a tabela sindicato existe
        inspector = inspect(engine)
        tabelas = inspector.get_table_names()
        
        if 'sindicato' in tabelas and 'empresa' not in tabelas:
            # Renomear a tabela
            db.execute(text("RENAME TABLE sindicato TO empresa"))
            db.commit()
            print("  ✅ Tabela 'sindicato' renomeada para 'empresa' com sucesso!")
            return True
        elif 'empresa' in tabelas:
            print("  ⚠️  Tabela 'empresa' já existe. Nada a fazer.")
            return True
        elif 'sindicato' not in tabelas:
            print("  ⚠️  Tabela 'sindicato' não existe. Nada a fazer.")
            return True
        else:
            print("  ⚠️  Erro: ambas as tabelas existem. Verifique manualmente.")
            return False
        
    except Exception as e:
        print(f"\n❌ Erro ao renomear tabela: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = rename_table()
    if not success:
        exit(1)






