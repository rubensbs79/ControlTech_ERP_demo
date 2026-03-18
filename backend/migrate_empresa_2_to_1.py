#!/usr/bin/env python3
"""
Script para migrar dados da empresa 2 para empresa 1 no novo banco de dados
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import pymysql

# Configurações do banco de origem (sindicato)
DB_ORIGEM = {
    'host': '172.16.98.8',
    'user': 'root',
    'password': '..Rubens096',
    'database': 'erp_sindicato'
}

# Configurações do banco de destino (controltech)
DB_DESTINO = {
    'host': '172.16.98.8',
    'user': 'root',
    'password': '..Rubens096',
    'database': 'controltech_erp'
}

def conectar_banco(config):
    """Conectar ao banco de dados"""
    url = f"mysql+pymysql://{config['user']}:{config['password']}@{config['host']}/{config['database']}"
    engine = create_engine(url, pool_pre_ping=True)
    return engine, sessionmaker(bind=engine)()

def migrar_dados():
    """Migrar dados da empresa 2 para empresa 1"""
    print("🔄 Iniciando migração de dados da empresa 2 para empresa 1...")
    
    # Conectar aos bancos
    print("\n📡 Conectando aos bancos de dados...")
    engine_origem, db_origem = conectar_banco(DB_ORIGEM)
    engine_destino, db_destino = conectar_banco(DB_DESTINO)
    
    try:
        # 1. Migrar empresa (empresa 2 -> empresa 1)
        print("\n📦 Migrando dados da empresa...")
        empresa_origem = db_origem.execute(text("SELECT * FROM empresa WHERE id = 2")).fetchone()
        if empresa_origem:
            # Verificar se empresa 1 já existe
            empresa_existe = db_destino.execute(text("SELECT id FROM empresa WHERE id = 1")).fetchone()
            if empresa_existe:
                # Atualizar empresa 1
                db_destino.execute(text("""
                    UPDATE empresa SET
                        razao_social = :razao_social,
                        nome_fantasia = :nome_fantasia,
                        cnpj = :cnpj,
                        endereco = :endereco,
                        email = :email,
                        telefone = :telefone,
                        valor_contribuicao_sugerido = :valor_contribuicao_sugerido
                    WHERE id = 1
                """), {
                    'razao_social': empresa_origem.razao_social,
                    'nome_fantasia': empresa_origem.nome_fantasia,
                    'cnpj': empresa_origem.cnpj,
                    'endereco': empresa_origem.endereco,
                    'email': empresa_origem.email,
                    'telefone': empresa_origem.telefone,
                    'valor_contribuicao_sugerido': empresa_origem.valor_contribuicao_sugerido
                })
            else:
                # Inserir como empresa 1
                db_destino.execute(text("""
                    INSERT INTO empresa (id, razao_social, nome_fantasia, cnpj, endereco, email, telefone, 
                                       valor_contribuicao_sugerido)
                    VALUES (1, :razao_social, :nome_fantasia, :cnpj, :endereco, :email, :telefone, 
                           :valor_contribuicao_sugerido)
                """), {
                    'razao_social': empresa_origem.razao_social,
                    'nome_fantasia': empresa_origem.nome_fantasia,
                    'cnpj': empresa_origem.cnpj,
                    'endereco': empresa_origem.endereco,
                    'email': empresa_origem.email,
                    'telefone': empresa_origem.telefone,
                    'valor_contribuicao_sugerido': empresa_origem.valor_contribuicao_sugerido
                })
            print("  ✅ Empresa migrada")
        else:
            print("  ⚠️  Empresa 2 não encontrada no banco de origem")
        
        # 2. Migrar usuários (empresa_id 2 -> 1)
        print("\n👥 Migrando usuários...")
        usuarios = db_origem.execute(text("SELECT * FROM usuarios WHERE empresa_id = 2")).fetchall()
        for usuario in usuarios:
            # Verificar se usuário já existe (por email)
            usuario_existe = db_destino.execute(
                text("SELECT id FROM usuarios WHERE email = :email"),
                {'email': usuario.email}
            ).fetchone()
            
            if not usuario_existe:
                # Inserir usuário com empresa_id = 1
                db_destino.execute(text("""
                    INSERT INTO usuarios (nome, cpf, email, telefone, endereco, senha_hash, tipo_usuario,
                                        ativo, pendente_aprovacao, empresa_id, classe_id, data_nascimento,
                                        is_master, created_at, updated_at)
                    VALUES (:nome, :cpf, :email, :telefone, :endereco, :senha_hash, :tipo_usuario,
                           :ativo, :pendente_aprovacao, 1, :classe_id, :data_nascimento,
                           :is_master, :created_at, :updated_at)
                """), {
                    'nome': usuario.nome,
                    'cpf': usuario.cpf,
                    'email': usuario.email,
                    'telefone': usuario.telefone,
                    'endereco': usuario.endereco,
                    'senha_hash': usuario.senha_hash,
                    'tipo_usuario': usuario.tipo_usuario,
                    'ativo': usuario.ativo,
                    'pendente_aprovacao': usuario.pendente_aprovacao if hasattr(usuario, 'pendente_aprovacao') else False,
                    'classe_id': usuario.classe_id if hasattr(usuario, 'classe_id') else None,
                    'data_nascimento': usuario.data_nascimento if hasattr(usuario, 'data_nascimento') else None,
                    'is_master': usuario.is_master if hasattr(usuario, 'is_master') else False,
                    'created_at': usuario.created_at if hasattr(usuario, 'created_at') else None,
                    'updated_at': usuario.updated_at if hasattr(usuario, 'updated_at') else None
                })
        print(f"  ✅ {len(usuarios)} usuários migrados")
        
        # 3. Migrar classes (se não existirem)
        print("\n📚 Migrando classes...")
        classes = db_origem.execute(text("SELECT * FROM classes")).fetchall()
        for classe in classes:
            classe_existe = db_destino.execute(
                text("SELECT id FROM classes WHERE id = :id"),
                {'id': classe.id}
            ).fetchone()
            if not classe_existe:
                db_destino.execute(text("""
                    INSERT INTO classes (id, nome, descricao, ativo, created_at, updated_at)
                    VALUES (:id, :nome, :descricao, :ativo, :created_at, :updated_at)
                """), {
                    'id': classe.id,
                    'nome': classe.nome,
                    'descricao': classe.descricao,
                    'ativo': classe.ativo,
                    'created_at': classe.created_at if hasattr(classe, 'created_at') else None,
                    'updated_at': classe.updated_at if hasattr(classe, 'updated_at') else None
                })
        print(f"  ✅ {len(classes)} classes migradas")
        
        # 4. Migrar campanhas (empresa_id 2 -> 1)
        print("\n🎯 Migrando campanhas...")
        campanhas = db_origem.execute(text("SELECT * FROM campanhas_eventos WHERE empresa_id = 2")).fetchall()
        for campanha in campanhas:
            campanha_existe = db_destino.execute(
                text("SELECT id FROM campanhas_eventos WHERE id = :id"),
                {'id': campanha.id}
            ).fetchone()
            if not campanha_existe:
                db_destino.execute(text("""
                    INSERT INTO campanhas_eventos (id, nome, descricao, data_inicio, data_fim, valor_padrao,
                                                  status, empresa_id, created_at, updated_at)
                    VALUES (:id, :nome, :descricao, :data_inicio, :data_fim, :valor_padrao,
                           :status, 1, :created_at, :updated_at)
                """), {
                    'id': campanha.id,
                    'nome': campanha.nome,
                    'descricao': campanha.descricao,
                    'data_inicio': campanha.data_inicio,
                    'data_fim': campanha.data_fim,
                    'valor_padrao': campanha.valor_padrao if hasattr(campanha, 'valor_padrao') else None,
                    'status': campanha.status if hasattr(campanha, 'status') else 'ativa',
                    'created_at': campanha.created_at if hasattr(campanha, 'created_at') else None,
                    'updated_at': campanha.updated_at if hasattr(campanha, 'updated_at') else None
                })
        print(f"  ✅ {len(campanhas)} campanhas migradas")
        
        # 5. Migrar categorias (empresa_id 2 -> 1)
        print("\n📁 Migrando categorias...")
        categorias = db_origem.execute(text("SELECT * FROM categorias_contribuicao WHERE empresa_id = 2")).fetchall()
        for categoria in categorias:
            categoria_existe = db_destino.execute(
                text("SELECT id FROM categorias_contribuicao WHERE id = :id"),
                {'id': categoria.id}
            ).fetchone()
            if not categoria_existe:
                db_destino.execute(text("""
                    INSERT INTO categorias_contribuicao (id, nome, descricao, ativo, empresa_id)
                    VALUES (:id, :nome, :descricao, :ativo, 1)
                """), {
                    'id': categoria.id,
                    'nome': categoria.nome,
                    'descricao': categoria.descricao,
                    'ativo': categoria.ativo
                })
        print(f"  ✅ {len(categorias)} categorias migradas")
        
        # 6. Migrar contribuições (empresa_id 2 -> 1, ajustar user_id)
        print("\n💰 Migrando contribuições...")
        contribuicoes = db_origem.execute(text("SELECT * FROM contribuicoes WHERE empresa_id = 2")).fetchall()
        for contrib in contribuicoes:
            # Buscar novo user_id no banco destino (por email)
            usuario_origem = db_origem.execute(
                text("SELECT email FROM usuarios WHERE id = :id"),
                {'id': contrib.usuario_id}
            ).fetchone()
            if usuario_origem:
                usuario_destino = db_destino.execute(
                    text("SELECT id FROM usuarios WHERE email = :email"),
                    {'email': usuario_origem.email}
                ).fetchone()
                if usuario_destino:
                    contrib_existe = db_destino.execute(
                        text("SELECT id FROM contribuicoes WHERE id = :id"),
                        {'id': contrib.id}
                    ).fetchone()
                    if not contrib_existe:
                        db_destino.execute(text("""
                            INSERT INTO contribuicoes (id, usuario_id, categoria_id, campanha_id, valor, data_contribuicao,
                                                     status, forma_pagamento, comprovante_path, observacoes, empresa_id,
                                                     created_at, updated_at)
                            VALUES (:id, :usuario_id, :categoria_id, :campanha_id, :valor, :data_contribuicao,
                                   :status, :forma_pagamento, :comprovante_path, :observacoes, 1,
                                   :created_at, :updated_at)
                        """), {
                            'id': contrib.id,
                            'usuario_id': usuario_destino.id,
                            'categoria_id': contrib.categoria_id,
                            'campanha_id': contrib.campanha_id,
                            'valor': contrib.valor,
                            'data_contribuicao': contrib.data_contribuicao,
                            'status': contrib.status,
                            'forma_pagamento': contrib.forma_pagamento if hasattr(contrib, 'forma_pagamento') else None,
                            'comprovante_path': contrib.comprovante_path,
                            'observacoes': contrib.observacoes,
                            'created_at': contrib.created_at if hasattr(contrib, 'created_at') else None,
                            'updated_at': contrib.updated_at if hasattr(contrib, 'updated_at') else None
                        })
        print(f"  ✅ {len(contribuicoes)} contribuições migradas")
        
        # 7. Migrar despesas (empresa_id 2 -> 1)
        print("\n💸 Migrando despesas...")
        despesas = db_origem.execute(text("SELECT * FROM despesas WHERE empresa_id = 2")).fetchall()
        for despesa in despesas:
            despesa_existe = db_destino.execute(
                text("SELECT id FROM despesas WHERE id = :id"),
                {'id': despesa.id}
            ).fetchone()
            if not despesa_existe:
                db_destino.execute(text("""
                    INSERT INTO despesas (id, tipo_despesa_id, categoria_id, campanha_id, valor, data_despesa,
                                        descricao, comprovante_path, empresa_id, created_at, updated_at)
                    VALUES (:id, :tipo_despesa_id, :categoria_id, :campanha_id, :valor, :data_despesa,
                           :descricao, :comprovante_path, 1, :created_at, :updated_at)
                """), {
                    'id': despesa.id,
                    'tipo_despesa_id': despesa.tipo_despesa_id,
                    'categoria_id': despesa.categoria_id if hasattr(despesa, 'categoria_id') else None,
                    'campanha_id': despesa.campanha_id if hasattr(despesa, 'campanha_id') else None,
                    'valor': despesa.valor,
                    'data_despesa': despesa.data_despesa,
                    'descricao': despesa.descricao,
                    'comprovante_path': despesa.comprovante_path,
                    'created_at': despesa.created_at if hasattr(despesa, 'created_at') else None,
                    'updated_at': despesa.updated_at if hasattr(despesa, 'updated_at') else None
                })
        print(f"  ✅ {len(despesas)} despesas migradas")
        
        # 8. Migrar tipos de despesa (sem empresa_id)
        print("\n📋 Migrando tipos de despesa...")
        tipos_despesa = db_origem.execute(text("SELECT * FROM tipos_despesa")).fetchall()
        for tipo in tipos_despesa:
            tipo_existe = db_destino.execute(
                text("SELECT id FROM tipos_despesa WHERE id = :id"),
                {'id': tipo.id}
            ).fetchone()
            if not tipo_existe:
                db_destino.execute(text("""
                    INSERT INTO tipos_despesa (id, nome, descricao, ativo)
                    VALUES (:id, :nome, :descricao, :ativo)
                """), {
                    'id': tipo.id,
                    'nome': tipo.nome,
                    'descricao': tipo.descricao,
                    'ativo': tipo.ativo
                })
        print(f"  ✅ {len(tipos_despesa)} tipos de despesa migrados")
        
        # 9. Migrar formas de pagamento (sem empresa_id)
        print("\n💳 Migrando formas de pagamento...")
        formas_pagamento = db_origem.execute(text("SELECT * FROM formas_pagamento")).fetchall()
        for forma in formas_pagamento:
            forma_existe = db_destino.execute(
                text("SELECT id FROM formas_pagamento WHERE id = :id"),
                {'id': forma.id}
            ).fetchone()
            if not forma_existe:
                db_destino.execute(text("""
                    INSERT INTO formas_pagamento (id, nome, ativo, empresa_id, created_at, updated_at)
                    VALUES (:id, :nome, :ativo, 1, :created_at, :updated_at)
                """), {
                    'id': forma.id,
                    'nome': forma.nome,
                    'ativo': forma.ativo,
                    'created_at': forma.created_at if hasattr(forma, 'created_at') else None,
                    'updated_at': forma.updated_at if hasattr(forma, 'updated_at') else None
                })
        print(f"  ✅ {len(formas_pagamento)} formas de pagamento migradas")
        
        # 10. Migrar configuração do sistema
        print("\n⚙️  Migrando configuração do sistema...")
        config = db_origem.execute(text("SELECT * FROM configuracao_sistema WHERE id = 1")).fetchone()
        if config:
            config_existe = db_destino.execute(
                text("SELECT id FROM configuracao_sistema WHERE id = 1")
            ).fetchone()
            if not config_existe:
                db_destino.execute(text("""
                    INSERT INTO configuracao_sistema (id, logomarca_login_path, titulo_sistema, tempo_sessao_minutos, created_at, updated_at)
                    VALUES (1, :logomarca_login_path, :titulo_sistema, :tempo_sessao_minutos, :created_at, :updated_at)
                """), {
                    'logomarca_login_path': config.logomarca_login_path if hasattr(config, 'logomarca_login_path') else None,
                    'titulo_sistema': config.titulo_sistema if hasattr(config, 'titulo_sistema') else 'ControlTech ERP',
                    'tempo_sessao_minutos': config.tempo_sessao_minutos if hasattr(config, 'tempo_sessao_minutos') else 5,
                    'created_at': config.created_at if hasattr(config, 'created_at') else None,
                    'updated_at': config.updated_at if hasattr(config, 'updated_at') else None
                })
            else:
                db_destino.execute(text("""
                    UPDATE configuracao_sistema SET
                        logomarca_login_path = :logomarca_login_path,
                        titulo_sistema = :titulo_sistema,
                        tempo_sessao_minutos = :tempo_sessao_minutos,
                        updated_at = :updated_at
                    WHERE id = 1
                """), {
                    'logomarca_login_path': config.logomarca_login_path if hasattr(config, 'logomarca_login_path') else None,
                    'titulo_sistema': config.titulo_sistema if hasattr(config, 'titulo_sistema') else 'ControlTech ERP',
                    'tempo_sessao_minutos': config.tempo_sessao_minutos if hasattr(config, 'tempo_sessao_minutos') else 5,
                    'updated_at': config.updated_at if hasattr(config, 'updated_at') else None
                })
        print("  ✅ Configuração do sistema migrada")
        
        # Commit todas as alterações
        db_destino.commit()
        print("\n✅ Migração concluída com sucesso!")
        
    except Exception as e:
        db_destino.rollback()
        print(f"\n❌ Erro durante a migração: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db_origem.close()
        db_destino.close()
    
    return True

if __name__ == "__main__":
    success = migrar_dados()
    sys.exit(0 if success else 1)

