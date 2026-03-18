#!/usr/bin/env python3
"""
Script para inicializar sistema de permissões
- Cria tipos de usuário padrão (admin, comum)
- Cria recursos do sistema
- Cria permissões padrão
"""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine, Base
from app.models.tipo_usuario import TipoUsuario
from app.models.recurso import Recurso
from app.models.permissao import Permissao
from app.models.usuario import Usuario

def criar_tabelas():
    """Criar tabelas se não existirem"""
    print("🔧 Criando tabelas do sistema de permissões...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tabelas criadas!")

def criar_tipos_usuario_padrao(db: Session):
    """Criar tipos de usuário padrão"""
    print("\n📦 Criando tipos de usuário padrão...")
    
    tipos = [
        {
            "nome": "admin",
            "descricao": "Administrador - Acesso total ao sistema",
            "ativo": True
        },
        {
            "nome": "comum",
            "descricao": "Usuário comum - Acesso limitado",
            "ativo": True
        }
    ]
    
    for tipo_data in tipos:
        tipo_existente = db.query(TipoUsuario).filter(TipoUsuario.nome == tipo_data["nome"]).first()
        if not tipo_existente:
            tipo = TipoUsuario(**tipo_data)
            db.add(tipo)
            print(f"  ✅ Tipo '{tipo_data['nome']}' criado")
        else:
            print(f"  ℹ️  Tipo '{tipo_data['nome']}' já existe")
    
    db.commit()

def criar_recursos_padrao(db: Session):
    """Criar recursos padrão do sistema"""
    print("\n📦 Criando recursos padrão...")
    
    recursos = [
        {"codigo": "usuarios", "nome": "Usuários", "descricao": "Gerenciamento de usuários"},
        {"codigo": "contribuicoes", "nome": "Contribuições", "descricao": "Gerenciamento de contribuições"},
        {"codigo": "despesas", "nome": "Despesas", "descricao": "Gerenciamento de despesas"},
        {"codigo": "dashboard", "nome": "Dashboard", "descricao": "Visualização do dashboard"},
        {"codigo": "sindicato", "nome": "Sindicato", "descricao": "Cadastro do sindicato"},
        {"codigo": "tabelas", "nome": "Tabelas", "descricao": "Gerenciamento de tabelas auxiliares"},
        {"codigo": "logs", "nome": "Logs", "descricao": "Visualização de logs"},
    ]
    
    recursos_criados = []
    
    for recurso_data in recursos:
        recurso_existente = db.query(Recurso).filter(Recurso.codigo == recurso_data["codigo"]).first()
        if not recurso_existente:
            recurso = Recurso(**recurso_data)
            db.add(recurso)
            recursos_criados.append(recurso)
            print(f"  ✅ Recurso '{recurso_data['codigo']}' criado")
        else:
            recurso = recurso_existente
            recursos_criados.append(recurso)
            print(f"  ℹ️  Recurso '{recurso_data['codigo']}' já existe")
    
    db.commit()
    return recursos_criados

def criar_permissoes_padrao(db: Session):
    """Criar permissões padrão"""
    print("\n📦 Criando permissões padrão...")
    
    # Buscar tipos
    tipo_admin = db.query(TipoUsuario).filter(TipoUsuario.nome == "admin").first()
    tipo_comum = db.query(TipoUsuario).filter(TipoUsuario.nome == "comum").first()
    
    if not tipo_admin or not tipo_comum:
        print("❌ Tipos de usuário não encontrados. Execute criar_tipos_usuario_padrao primeiro.")
        return
    
    # Buscar todos os recursos
    recursos = db.query(Recurso).all()
    
    if not recursos:
        print("❌ Recursos não encontrados. Execute criar_recursos_padrao primeiro.")
        return
    
    # Permissões para ADMIN (acesso total)
    print("\n  🔐 Configurando permissões para ADMIN:")
    for recurso in recursos:
        permissao_existente = db.query(Permissao).filter(
            Permissao.tipo_usuario_id == tipo_admin.id,
            Permissao.recurso_id == recurso.id
        ).first()
        
        if not permissao_existente:
            permissao = Permissao(
                tipo_usuario_id=tipo_admin.id,
                recurso_id=recurso.id,
                pode_visualizar=True,
                pode_criar=True,
                pode_editar=True,
                pode_excluir=True
            )
            db.add(permissao)
            print(f"    ✅ {recurso.nome}: Acesso total")
    
    # Permissões para COMUM (acesso limitado)
    print("\n  👤 Configurando permissões para COMUM:")
    recursos_comum = ["contribuicoes", "dashboard"]
    
    for recurso in recursos:
        if recurso.codigo in recursos_comum:
            permissao_existente = db.query(Permissao).filter(
                Permissao.tipo_usuario_id == tipo_comum.id,
                Permissao.recurso_id == recurso.id
            ).first()
            
            if not permissao_existente:
                if recurso.codigo == "contribuicoes":
                    permissao = Permissao(
                        tipo_usuario_id=tipo_comum.id,
                        recurso_id=recurso.id,
                        pode_visualizar=True,
                        pode_criar=True,  # Pode criar suas próprias contribuições
                        pode_editar=False,
                        pode_excluir=False
                    )
                elif recurso.codigo == "dashboard":
                    permissao = Permissao(
                        tipo_usuario_id=tipo_comum.id,
                        recurso_id=recurso.id,
                        pode_visualizar=True,
                        pode_criar=False,
                        pode_editar=False,
                        pode_excluir=False
                    )
                else:
                    continue
                
                db.add(permissao)
                print(f"    ✅ {recurso.nome}: Visualizar e Criar")
        else:
            permissao_existente = db.query(Permissao).filter(
                Permissao.tipo_usuario_id == tipo_comum.id,
                Permissao.recurso_id == recurso.id
            ).first()
            
            if not permissao_existente:
                # Sem permissões para outros recursos
                permissao = Permissao(
                    tipo_usuario_id=tipo_comum.id,
                    recurso_id=recurso.id,
                    pode_visualizar=False,
                    pode_criar=False,
                    pode_editar=False,
                    pode_excluir=False
                )
                db.add(permissao)
    
    db.commit()
    print("\n✅ Permissões padrão criadas!")

def main():
    print("════════════════════════════════════════════════════════════")
    print("  🚀 INICIALIZANDO SISTEMA DE PERMISSÕES")
    print("════════════════════════════════════════════════════════════")
    
    db: Session = SessionLocal()
    
    try:
        # Criar tabelas
        criar_tabelas()
        
        # Criar tipos de usuário
        criar_tipos_usuario_padrao(db)
        
        # Criar recursos
        criar_recursos_padrao(db)
        
        # Criar permissões
        criar_permissoes_padrao(db)
        
        print("\n════════════════════════════════════════════════════════════")
        print("  ✅ SISTEMA DE PERMISSÕES INICIALIZADO COM SUCESSO!")
        print("════════════════════════════════════════════════════════════")
        
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()






