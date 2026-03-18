#!/usr/bin/env python3
"""
Script para corrigir usuários existentes que podem não ter o campo pendente_aprovacao
ou que precisam ter esse campo definido como False
"""
from app.core.database import SessionLocal
from app.models.usuario import Usuario

def fix_usuarios():
    db = SessionLocal()
    try:
        usuarios = db.query(Usuario).all()
        print(f"📊 Total de usuários encontrados: {len(usuarios)}")
        
        atualizados = 0
        for usuario in usuarios:
            # Se o campo não existe ou é None, definir como False
            if not hasattr(usuario, 'pendente_aprovacao') or usuario.pendente_aprovacao is None:
                usuario.pendente_aprovacao = False
                atualizados += 1
                print(f"  ✅ Usuário {usuario.id} ({usuario.nome}): pendente_aprovacao definido como False")
        
        if atualizados > 0:
            db.commit()
            print(f"\n✅ {atualizados} usuário(s) atualizado(s) com sucesso!")
        else:
            print("\n✅ Todos os usuários já estão com pendente_aprovacao definido corretamente.")
        
        return True
    except Exception as e:
        print(f"❌ Erro ao atualizar usuários: {e}")
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    print("🔧 Corrigindo campo pendente_aprovacao nos usuários...")
    success = fix_usuarios()
    if success:
        print("\n✅ Processo concluído!")
    else:
        print("\n❌ Erro no processo!")
        exit(1)






