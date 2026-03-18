#!/usr/bin/env python3
"""
Script simplificado para executar apenas a migration de classes
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.core.database import SessionLocal

def executar_migration():
    db = SessionLocal()
    try:
        print("🔧 Executando migration de classes...")
        
        # 1. Criar tabela classes
        print("\n📦 Criando tabela classes...")
        db.execute(text("""
            CREATE TABLE IF NOT EXISTS classes (
                id INTEGER AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(100) NOT NULL UNIQUE,
                descricao TEXT,
                ativo BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_nome (nome)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """))
        print("  ✅ Tabela classes criada/verificada")
        
        # 2. Inserir classes iniciais
        print("\n📦 Populando classes iniciais...")
        classes_iniciais = [
            ("Classe_Padrao", "Classe padrão para usuários existentes"),
            ("Especialista de Execução Penal", "Especialista de Execução Penal"),
            ("Analista de Especialista de Execução Penal", "Analista de Especialista de Execução Penal"),
        ]
        
        for nome, descricao in classes_iniciais:
            db.execute(text("""
                INSERT IGNORE INTO classes (nome, descricao, ativo) 
                VALUES (:nome, :descricao, TRUE)
            """), {"nome": nome, "descricao": descricao})
        print("  ✅ Classes iniciais criadas")
        
        db.commit()
        
        # 3. Adicionar coluna classe_id
        print("\n📦 Adicionando coluna classe_id...")
        try:
            db.execute(text("ALTER TABLE usuarios ADD COLUMN classe_id INTEGER NULL"))
            db.commit()
            print("  ✅ Coluna classe_id adicionada")
        except Exception as e:
            if "Duplicate column name" in str(e) or "already exists" in str(e):
                print("  ✅ Coluna classe_id já existe")
                db.rollback()
            else:
                raise
        
        # 4. Atualizar usuários existentes
        print("\n📦 Atualizando usuários existentes...")
        result = db.execute(text("SELECT id FROM classes WHERE nome = 'Classe_Padrao' LIMIT 1"))
        classe_padrao_id = result.fetchone()
        if classe_padrao_id:
            classe_padrao_id = classe_padrao_id[0]
            result = db.execute(text("""
                UPDATE usuarios 
                SET classe_id = :classe_id 
                WHERE classe_id IS NULL
            """), {"classe_id": classe_padrao_id})
            db.commit()
            print(f"  ✅ {result.rowcount} usuário(s) atualizado(s) com Classe_Padrao")
        else:
            print("  ⚠️  Classe_Padrao não encontrada")
        
        print("\n✅ Migration executada com sucesso!")
        return True
        
    except Exception as e:
        print(f"\n❌ Erro ao executar migration: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = executar_migration()
    sys.exit(0 if success else 1)




