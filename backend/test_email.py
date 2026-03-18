#!/usr/bin/env python3
"""
Script para testar envio de email
"""
import sys
import os

# Adicionar o diretório raiz do backend ao sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.sindicato import Sindicato
from app.services.email_service import enviar_email

def testar_envio_email(destinatario: str):
    """Testa o envio de email para um destinatário"""
    print("════════════════════════════════════════════════════════════")
    print("  📧 TESTE DE ENVIO DE EMAIL")
    print("════════════════════════════════════════════════════════════")
    print()
    
    db: Session = SessionLocal()
    
    try:
        # Verificar configurações SMTP
        sindicato = db.query(Sindicato).first()
        
        if not sindicato:
            print("❌ Nenhum sindicato cadastrado no banco de dados.")
            print("   Configure primeiro o cadastro do sindicato.")
            return False
        
        print("📋 Configurações SMTP encontradas:")
        print(f"   Email: {sindicato.email_smtp or '❌ NÃO CONFIGURADO'}")
        print(f"   Servidor: {sindicato.servidor_smtp or '❌ NÃO CONFIGURADO'}")
        print(f"   Porta: {sindicato.porta_smtp or '❌ NÃO CONFIGURADO'}")
        print(f"   TLS: {sindicato.usar_tls}")
        print(f"   Senha: {'✅ Configurada' if sindicato.senha_smtp else '❌ NÃO CONFIGURADA'}")
        print()
        
        # Verificar se todas as configurações estão presentes
        if not sindicato.email_smtp or not sindicato.senha_smtp or not sindicato.servidor_smtp or not sindicato.porta_smtp:
            print("❌ ERRO: Configurações SMTP incompletas!")
            print()
            print("📝 Configure as configurações SMTP no cadastro do sindicato:")
            print("   1. Acesse o sistema como admin")
            print("   2. Vá em 'Sindicato' no menu")
            print("   3. Preencha os campos de configuração de email:")
            print("      - Email SMTP (ex: seuemail@gmail.com)")
            print("      - Senha SMTP (senha de app do Gmail)")
            print("      - Servidor SMTP (ex: smtp.gmail.com)")
            print("      - Porta SMTP (ex: 587)")
            print("      - Usar TLS (deixe marcado)")
            return False
        
        # Enviar email de teste
        print(f"📤 Enviando email de teste para: {destinatario}")
        print()
        
        assunto = "Teste de Email - ERP Sindicato"
        corpo_html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #1976d2; color: white; padding: 20px; text-align: center; }}
                .content {{ padding: 20px; background-color: #f5f5f5; }}
                .footer {{ padding: 20px; text-align: center; color: #666; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>ERP Sindicato</h1>
                </div>
                <div class="content">
                    <h2>Email de Teste</h2>
                    <p>Este é um email de teste do sistema ERP Sindicato.</p>
                    <p>Se você recebeu este email, significa que a configuração de envio de emails está funcionando corretamente!</p>
                    <p><strong>Sindicato:</strong> {sindicato.nome_fantasia}</p>
                    <p><strong>Email do remetente:</strong> {sindicato.email_smtp}</p>
                </div>
                <div class="footer">
                    <p>Este é um email automático, por favor não responda.</p>
                    <p>ERP Sindicato - Sistema de Gestão</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        enviar_email(db, destinatario, assunto, corpo_html)
        
        print("✅ Email enviado com sucesso!")
        print()
        print("📬 Verifique a caixa de entrada do destinatário.")
        print("   Se não encontrar, verifique também a pasta de spam/lixo eletrônico.")
        print()
        return True
        
    except Exception as e:
        print(f"❌ ERRO ao enviar email: {e}")
        print()
        print("🔍 Detalhes do erro:")
        import traceback
        traceback.print_exc()
        print()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        destinatario = sys.argv[1]
    else:
        destinatario = "rubensbs@gmail.com"
    
    testar_envio_email(destinatario)






