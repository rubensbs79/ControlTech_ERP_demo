#!/usr/bin/env python3
"""
Script para criar usuário admin inicial no sistema
"""
import sys
from app.core.database import SessionLocal
from app.models.usuario import Usuario, TipoUsuario
from app.core.security import get_password_hash

def create_admin():
    db = SessionLocal()
    try:
        # Verificar se já existe admin
        existing = db.query(Usuario).filter(
            Usuario.email == "admin@example.com"
        ).first()
        
        if existing:
            print("⚠️  Usuário admin já existe!")
            print(f"Email: {existing.email}")
            response = input("Deseja redefinir a senha? (s/n): ")
            if response.lower() == 's':
                new_password = input("Digite a nova senha (mínimo 8 caracteres): ")
                if len(new_password) < 8:
                    print("❌ Senha deve ter no mínimo 8 caracteres!")
                    return
                existing.senha_hash = get_password_hash(new_password)
                db.commit()
                print("✅ Senha do admin atualizada com sucesso!")
            return
        
        # Criar novo admin
        nome = input("Digite o nome do administrador (Enter para padrão 'Administrador'): ").strip()
        if not nome:
            nome = "Administrador"
        
        email = input("Digite o email do administrador (Enter para padrão 'admin@example.com'): ").strip()
        if not email:
            email = "admin@example.com"
        
        cpf = input("Digite o CPF do administrador (Enter para padrão '00000000000'): ").strip()
        if not cpf:
            cpf = "00000000000"
        
        telefone = input("Digite o telefone do administrador (Enter para padrão): ").strip()
        if not telefone:
            telefone = "(00) 00000-0000"
        
        endereco = input("Digite o endereço do administrador (Enter para padrão): ").strip()
        if not endereco:
            endereco = "Endereço"
        
        senha = input("Digite a senha do administrador (mínimo 8 caracteres): ").strip()
        if len(senha) < 8:
            print("❌ Senha deve ter no mínimo 8 caracteres!")
            return
        
        admin = Usuario(
            nome=nome,
            cpf=cpf,
            email=email,
            telefone=telefone,
            endereco=endereco,
            senha_hash=get_password_hash(senha),
            tipo_usuario=TipoUsuario.ADMIN,
            ativo=True
        )
        
        db.add(admin)
        db.commit()
        db.refresh(admin)
        
        print("\n✅ Usuário admin criado com sucesso!")
        print(f"   ID: {admin.id}")
        print(f"   Nome: {admin.nome}")
        print(f"   Email: {admin.email}")
        print(f"   Tipo: {admin.tipo_usuario.value}")
        print("\n⚠️  IMPORTANTE: Anote essas credenciais e altere a senha após o primeiro login!")
        
    except Exception as e:
        print(f"❌ Erro ao criar admin: {e}")
        db.rollback()
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    create_admin()






