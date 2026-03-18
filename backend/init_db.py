#!/usr/bin/env python3
"""
Script para inicializar o banco de dados - cria as tabelas
"""
from app.core.database import engine, Base
from app.models import Usuario, Sindicato, CategoriaContribuicao, Contribuicao, TipoDespesa, Despesa, LogExclusao

def init_db():
    print("🔧 Criando tabelas no banco de dados...")
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Tabelas criadas com sucesso!")
    except Exception as e:
        print(f"❌ Erro ao criar tabelas: {e}")
        print("\n💡 Verifique:")
        print("   1. Se o MySQL está rodando")
        print("   2. Se o banco de dados 'erp_sindicato' existe")
        print("   3. Se as credenciais no .env estão corretas")
        return False
    return True

if __name__ == "__main__":
    success = init_db()
    if success:
        print("\n📝 Próximos passos:")
        print("   1. Execute: python create_admin.py")
        print("   2. Execute: uvicorn app.main:app --reload")
    else:
        exit(1)

