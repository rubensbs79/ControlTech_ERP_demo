#!/usr/bin/env python3
"""
Script para configurar SMTP do Gmail no banco de dados
"""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.sindicato import Sindicato

def configurar_smtp_gmail():
    """Configura servidor SMTP do Gmail"""
    print("════════════════════════════════════════════════════════════")
    print("  🔧 CONFIGURANDO SERVIDOR SMTP GMAIL")
    print("════════════════════════════════════════════════════════════")
    print()
    
    db: Session = SessionLocal()
    
    try:
        sindicato = db.query(Sindicato).first()
        
        if not sindicato:
            print("❌ Nenhum sindicato cadastrado no banco de dados.")
            return False
        
        print("📋 Configuração atual:")
        print(f"   Email SMTP: {sindicato.email_smtp or 'NÃO CONFIGURADO'}")
        print(f"   Servidor: {sindicato.servidor_smtp or 'NÃO CONFIGURADO'}")
        print(f"   Porta: {sindicato.porta_smtp or 'NÃO CONFIGURADO'}")
        print()
        
        # Configurar Gmail
        print("🔧 Configurando servidor SMTP do Gmail...")
        sindicato.servidor_smtp = "smtp.gmail.com"
        sindicato.porta_smtp = 587
        sindicato.usar_tls = True
        
        db.commit()
        
        print()
        print("✅ Configuração SMTP aplicada:")
        print(f"   Servidor: {sindicato.servidor_smtp}")
        print(f"   Porta: {sindicato.porta_smtp}")
        print(f"   TLS: {sindicato.usar_tls}")
        print()
        print("📝 IMPORTANTE:")
        print("   Para usar Gmail, você precisa de uma 'Senha de App':")
        print("   1. Acesse: https://myaccount.google.com/apppasswords")
        print("   2. Crie uma senha de app para 'Mail'")
        print("   3. Use essa senha no campo 'Senha SMTP'")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    configurar_smtp_gmail()






