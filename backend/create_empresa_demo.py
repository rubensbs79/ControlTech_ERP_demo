#!/usr/bin/env python3
"""
Script para criar empresa demo para demonstração do sistema
"""
import sys
from decimal import Decimal
from app.core.database import SessionLocal
from app.models.sindicato import Sindicato
from app.models.usuario import Usuario, TipoUsuario
from app.models.classe import Classe
from app.models.categoria_contribuicao import CategoriaContribuicao
from app.models.campanha_evento import CampanhaEvento, StatusCampanha
from app.core.security import get_password_hash
from datetime import date

def create_empresa_demo():
    db = SessionLocal()
    try:
        # Verificar se já existe empresa demo
        existing = db.query(Sindicato).filter(
            Sindicato.cnpj == "12345678000190"
        ).first()
        
        if existing:
            print("⚠️  Empresa demo já existe!")
            print(f"ID: {existing.id}")
            print(f"Nome: {existing.nome_fantasia}")
            response = input("Deseja recriar? Isso apagará a empresa existente e seus dados relacionados! (s/n): ")
            if response.lower() != 's':
                print("Operação cancelada.")
                return
            # Deletar empresa existente e dados relacionados
            db.query(Usuario).filter(Usuario.empresa_id == existing.id).delete()
            db.query(Classe).filter(Classe.empresa_id == existing.id).delete()
            db.query(CategoriaContribuicao).filter(CategoriaContribuicao.empresa_id == existing.id).delete()
            db.delete(existing)
            db.commit()
        
        # Criar empresa demo
        empresa_demo = Sindicato(
            razao_social="Sindicato Demo de Trabalhadores LTDA",
            nome_fantasia="Sindicato Demo",
            cnpj="12345678000190",
            endereco="Rua Exemplo, 123 - Centro - São Paulo/SP - CEP 01000-000",
            email="demo@sindicato.com.br",
            telefone="(11) 1234-5678",
            valor_contribuicao_sugerido=Decimal("50.00"),
            nome_menu_sindicato="Sindicato",
            nome_sistema="ERP Sindicato - Demo",
            email_smtp=None,
            senha_smtp=None,
            servidor_smtp=None,
            porta_smtp=None,
            usar_tls=True,
            nome_desenvolvedor="Sistema Demo",
            email_contato="contato@demo.com.br",
            telefone_contato="(11) 1234-5678"
        )
        
        db.add(empresa_demo)
        db.flush()  # Para obter o ID
        
        # Criar usuário admin para a empresa demo
        admin_demo = Usuario(
            nome="Administrador Demo",
            cpf="11111111111",
            email="admin@demo.com.br",
            telefone="(11) 98765-4321",
            endereco="Endereço do Admin Demo",
            senha_hash=get_password_hash("demo123456"),
            tipo_usuario=TipoUsuario.ADMIN.value,
            ativo=True,
            pendente_aprovacao=False,
            empresa_id=empresa_demo.id,
            is_master=False
        )
        
        db.add(admin_demo)
        
        # Criar algumas classes (campanhas) demo
        classes_demo = [
            Classe(
                nome="Campanha 2024 - Janeiro",
                descricao="Campanha de contribuições de janeiro de 2024",
                empresa_id=empresa_demo.id
            ),
            Classe(
                nome="Campanha 2024 - Fevereiro",
                descricao="Campanha de contribuições de fevereiro de 2024",
                empresa_id=empresa_demo.id
            ),
            Classe(
                nome="Campanha Anual 2024",
                descricao="Campanha anual de contribuições de 2024",
                empresa_id=empresa_demo.id
            )
        ]
        
        for classe in classes_demo:
            db.add(classe)
        
        # Criar categorias demo
        categorias_demo = [
            CategoriaContribuicao(
                nome="Mensalidade",
                descricao="Mensalidade regular",
                empresa_id=empresa_demo.id
            ),
            CategoriaContribuicao(
                nome="Taxa Extra",
                descricao="Taxa extra para eventos",
                empresa_id=empresa_demo.id
            ),
            CategoriaContribuicao(
                nome="Contribuição Voluntária",
                descricao="Contribuições voluntárias",
                empresa_id=empresa_demo.id
            )
        ]
        
        for categoria in categorias_demo:
            db.add(categoria)
        
        # Criar campanha padrão para a empresa demo
        campanha_padrao = CampanhaEvento(
            nome="Campanha Padrão",
            descricao="Campanha padrão para contribuições gerais e históricas",
            data_inicio=date(2000, 1, 1),
            data_fim=None,
            status=StatusCampanha.ATIVA,
            empresa_id=empresa_demo.id,
            is_padrao=True
        )
        
        db.add(campanha_padrao)
        
        db.commit()
        db.refresh(empresa_demo)
        db.refresh(admin_demo)
        
        print("\n✅ Empresa demo criada com sucesso!")
        print(f"\n📋 Dados da Empresa:")
        print(f"   ID: {empresa_demo.id}")
        print(f"   Razão Social: {empresa_demo.razao_social}")
        print(f"   Nome Fantasia: {empresa_demo.nome_fantasia}")
        print(f"   CNPJ: {empresa_demo.cnpj}")
        print(f"   Email: {empresa_demo.email}")
        
        print(f"\n👤 Usuário Admin Demo:")
        print(f"   Email: {admin_demo.email}")
        print(f"   Senha: demo123456")
        print(f"   Tipo: {admin_demo.tipo_usuario}")
        
        print(f"\n📊 Recursos Criados:")
        print(f"   - 3 Classes (Campanhas)")
        print(f"   - 3 Categorias de Contribuição")
        print(f"\n⚠️  Esta empresa está pronta para demonstração online!")
        
    except Exception as e:
        print(f"❌ Erro ao criar empresa demo: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    create_empresa_demo()


