#!/usr/bin/env python3
"""
Script para criar tabela classes, popular dados iniciais e atualizar usuarios
"""
from sqlalchemy import text
from app.core.database import SessionLocal, engine

def update_database():
    db = SessionLocal()
    try:
        print("🔧 Atualizando banco de dados - Classes...")
        
        # Criar tabela classes se não existir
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
        
        # Verificar se a coluna classe_id existe na tabela usuarios
        print("\n📦 Verificando coluna classe_id em usuarios...")
        result = db.execute(text("""
            SELECT COUNT(*) as count 
            FROM information_schema.COLUMNS 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = 'usuarios' 
            AND COLUMN_NAME = 'classe_id'
        """))
        if result.fetchone()[0] == 0:
            db.execute(text("ALTER TABLE usuarios ADD COLUMN classe_id INTEGER NULL"))
            print("  ✅ Campo classe_id adicionado")
            
            # Adicionar ForeignKey constraint após criar a coluna
            try:
                db.execute(text("ALTER TABLE usuarios ADD CONSTRAINT fk_usuario_classe FOREIGN KEY (classe_id) REFERENCES classes(id)"))
                print("  ✅ ForeignKey constraint adicionado")
            except Exception as e:
                print(f"  ⚠️  Não foi possível adicionar ForeignKey constraint: {e}")
                print("  ℹ️  O campo classe_id foi criado, mas sem constraint. Execute manualmente se necessário.")
        else:
            print("  ✅ Campo classe_id já existe")
        
        # Popular classes iniciais
        print("\n📦 Populando classes iniciais...")
        classes_iniciais = [
            ("Classe_Padrao", "Classe padrão para usuários existentes"),
            ("Especialista de Execução Penal", "Especialista de Execução Penal"),
            ("Analista de Especialista de Execução Penal", "Analista de Especialista de Execução Penal"),
        ]
        
        for nome, descricao in classes_iniciais:
            # Verificar se a classe já existe
            result = db.execute(text("SELECT COUNT(*) FROM classes WHERE nome = :nome"), {"nome": nome})
            if result.fetchone()[0] == 0:
                db.execute(text("""
                    INSERT INTO classes (nome, descricao, ativo) 
                    VALUES (:nome, :descricao, TRUE)
                """), {"nome": nome, "descricao": descricao})
                print(f"  ✅ Classe '{nome}' criada")
            else:
                print(f"  ✅ Classe '{nome}' já existe")
        
        db.commit()
        
        # Atualizar usuários existentes para usar Classe_Padrao
        print("\n📦 Atualizando usuários existentes...")
        # Obter ID da classe padrão
        result = db.execute(text("SELECT id FROM classes WHERE nome = 'Classe_Padrao'"))
        classe_padrao_id = result.fetchone()
        if classe_padrao_id:
            classe_padrao_id = classe_padrao_id[0]
            # Atualizar usuários que não têm classe definida
            result = db.execute(text("""
                UPDATE usuarios 
                SET classe_id = :classe_id 
                WHERE classe_id IS NULL
            """), {"classe_id": classe_padrao_id})
            print(f"  ✅ {result.rowcount} usuário(s) atualizado(s) com Classe_Padrao")
        else:
            print("  ⚠️  Classe_Padrao não encontrada, pulando atualização de usuários")
        
        db.commit()
        print("\n✅ Banco de dados atualizado com sucesso!")
        return True
        
    except Exception as e:
        print(f"\n❌ Erro ao atualizar banco de dados: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = update_database()
    if not success:
        exit(1)

