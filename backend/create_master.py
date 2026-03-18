#!/usr/bin/env python3
"""
Script para criar usuário master com acesso a todas as empresas
"""
import sys
from app.core.database import SessionLocal
from app.models.usuario import Usuario, TipoUsuario
from app.core.security import get_password_hash

def create_master():
    db = SessionLocal()
    try:
        # Verificar se já existe master
        existing = db.query(Usuario).filter(
            Usuario.email == "master@adm.com"
        ).first()
        
        if existing:
            print("⚠️  Usuário master já existe!")
            print(f"Email: {existing.email}")
            response = input("Deseja redefinir a senha? (s/n): ")
            if response.lower() == 's':
                existing.senha_hash = get_password_hash("..suporte096")
                existing.is_master = True
                existing.tipo_usuario = TipoUsuario.MASTER.value
                existing.ativo = True
                existing.pendente_aprovacao = False
                existing.empresa_id = None  # Master não tem empresa específica
                db.commit()
                print("✅ Senha do master atualizada com sucesso!")
            return
        
        # Criar novo master
        master = Usuario(
            nome="Master Administrador",
            cpf="00000000000",
            email="master@adm.com",
            telefone="(00) 00000-0000",
            endereco="Sistema Master",
            senha_hash=get_password_hash("..suporte096"),
            tipo_usuario=TipoUsuario.MASTER.value,
            ativo=True,
            pendente_aprovacao=False,
            is_master=True,
            empresa_id=None  # Master não tem empresa específica
        )
        
        db.add(master)
        db.commit()
        db.refresh(master)
        
        print("\n✅ Usuário master criado com sucesso!")
        print(f"   ID: {master.id}")
        print(f"   Nome: {master.nome}")
        print(f"   Email: {master.email}")
        print(f"   Senha: ..suporte096")
        print(f"   Tipo: {master.tipo_usuario}")
        print(f"   Master: {master.is_master}")
        print("\n⚠️  IMPORTANTE: Este usuário tem acesso a TODAS as empresas do sistema!")
        
    except Exception as e:
        print(f"❌ Erro ao criar master: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    create_master()






