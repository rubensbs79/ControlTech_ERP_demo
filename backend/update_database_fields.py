#!/usr/bin/env python3
"""
Script para adicionar novos campos ao banco de dados de forma segura
"""
from sqlalchemy import text
from app.core.database import SessionLocal, engine

def update_database():
    db = SessionLocal()
    try:
        print("🔧 Atualizando banco de dados...")
        
        # Verificar e adicionar campos na tabela usuarios
        print("\n📦 Atualizando tabela usuarios...")
        
        # Verificar se pendente_aprovacao existe
        result = db.execute(text("""
            SELECT COUNT(*) as count 
            FROM information_schema.COLUMNS 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = 'usuarios' 
            AND COLUMN_NAME = 'pendente_aprovacao'
        """))
        if result.fetchone()[0] == 0:
            db.execute(text("ALTER TABLE usuarios ADD COLUMN pendente_aprovacao BOOLEAN DEFAULT FALSE"))
            print("  ✅ Campo pendente_aprovacao adicionado")
        else:
            print("  ✅ Campo pendente_aprovacao já existe")
        
        # Verificar se token_recuperacao existe
        result = db.execute(text("""
            SELECT COUNT(*) as count 
            FROM information_schema.COLUMNS 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = 'usuarios' 
            AND COLUMN_NAME = 'token_recuperacao'
        """))
        if result.fetchone()[0] == 0:
            db.execute(text("ALTER TABLE usuarios ADD COLUMN token_recuperacao VARCHAR(255) NULL"))
            print("  ✅ Campo token_recuperacao adicionado")
        else:
            print("  ✅ Campo token_recuperacao já existe")
        
        # Verificar se token_recuperacao_expira existe
        result = db.execute(text("""
            SELECT COUNT(*) as count 
            FROM information_schema.COLUMNS 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = 'usuarios' 
            AND COLUMN_NAME = 'token_recuperacao_expira'
        """))
        if result.fetchone()[0] == 0:
            db.execute(text("ALTER TABLE usuarios ADD COLUMN token_recuperacao_expira TIMESTAMP NULL"))
            print("  ✅ Campo token_recuperacao_expira adicionado")
        else:
            print("  ✅ Campo token_recuperacao_expira já existe")
        
        # Atualizar usuários existentes
        db.execute(text("UPDATE usuarios SET pendente_aprovacao = FALSE WHERE pendente_aprovacao IS NULL"))
        print("  ✅ Usuários existentes atualizados")
        
        # Verificar e adicionar campos na tabela empresa
        print("\n📦 Atualizando tabela empresa...")
        
        campos_empresa = [
            ('email_smtp', 'VARCHAR(255) NULL'),
            ('senha_smtp', 'VARCHAR(255) NULL'),
            ('servidor_smtp', 'VARCHAR(255) NULL'),
            ('porta_smtp', 'INTEGER NULL'),
            ('usar_tls', 'BOOLEAN DEFAULT TRUE'),
            ('nome_menu_sindicato', "VARCHAR(50) NULL DEFAULT 'Sindicato'"),
            ('nome_sistema', "VARCHAR(255) NULL DEFAULT 'ERP Sindicato'"),
            ('logomarca_path', 'VARCHAR(500) NULL'),
            ('logomarca_sidebar_path', 'VARCHAR(500) NULL'),
            ('nome_desenvolvedor', 'VARCHAR(255) NULL'),
            ('email_contato', 'VARCHAR(255) NULL'),
            ('telefone_contato', 'VARCHAR(20) NULL'),
        ]
        
        for campo, tipo in campos_empresa:
            result = db.execute(text(f"""
                SELECT COUNT(*) as count 
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE() 
                AND TABLE_NAME = 'empresa' 
                AND COLUMN_NAME = '{campo}'
            """))
            if result.fetchone()[0] == 0:
                db.execute(text(f"ALTER TABLE empresa ADD COLUMN {campo} {tipo}"))
                print(f"  ✅ Campo {campo} adicionado")
            else:
                print(f"  ✅ Campo {campo} já existe")
        
        # Verificar e adicionar campos na tabela logs_exclusao
        print("\n📦 Atualizando tabela logs_exclusao...")
        
        campos_logs = [
            ('restaurado', 'BOOLEAN DEFAULT FALSE'),
            ('restaurado_por', 'INTEGER NULL'),
            ('data_restauracao', 'TIMESTAMP NULL'),
        ]
        
        for campo, tipo in campos_logs:
            result = db.execute(text(f"""
                SELECT COUNT(*) as count 
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE() 
                AND TABLE_NAME = 'logs_exclusao' 
                AND COLUMN_NAME = '{campo}'
            """))
            if result.fetchone()[0] == 0:
                db.execute(text(f"ALTER TABLE logs_exclusao ADD COLUMN {campo} {tipo}"))
                print(f"  ✅ Campo {campo} adicionado")
            else:
                print(f"  ✅ Campo {campo} já existe")
        
        # Corrigir constraint do excluido_por se necessário
        print("\n🔧 Verificando constraints...")
        try:
            # Tentar modificar excluido_por para permitir NULL
            db.execute(text("ALTER TABLE logs_exclusao MODIFY excluido_por INTEGER NULL"))
            print("  ✅ Campo excluido_por pode ser NULL agora")
        except Exception as e:
            print(f"  ⚠️  Não foi possível modificar excluido_por: {e}")
        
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

