from sqlalchemy import Column, Integer, String, Text, Numeric, TIMESTAMP, Boolean
from sqlalchemy.sql import func
from app.core.database import Base


class Sindicato(Base):
    __tablename__ = "empresa"

    id = Column(Integer, primary_key=True, index=True)
    razao_social = Column(String(255), nullable=False)
    nome_fantasia = Column(String(255), nullable=False)
    cnpj = Column(String(18), unique=True, nullable=False, index=True)
    endereco = Column(Text, nullable=False)
    email = Column(String(255), nullable=False)
    telefone = Column(String(20), nullable=False)
    valor_contribuicao_sugerido = Column(Numeric(10, 2), default=0.00)
    nome_menu_sindicato = Column(String(50), nullable=True, default='Sindicato')
    nome_sistema = Column(String(255), nullable=True, default='ERP Sindicato')
    nome_botao_contribuicoes = Column(String(50), nullable=True, default='Contribuições')
    nome_botao_minhas_contribuicoes = Column(String(50), nullable=True, default='Minhas Contribuições')
    # Configurações de email SMTP
    email_smtp = Column(String(255), nullable=True)
    senha_smtp = Column(String(255), nullable=True)
    servidor_smtp = Column(String(255), nullable=True)
    porta_smtp = Column(Integer, nullable=True)
    usar_tls = Column(Boolean, default=True)
    logomarca_path = Column(String(500), nullable=True)
    logomarca_sidebar_path = Column(String(500), nullable=True)
    nome_desenvolvedor = Column(String(255), nullable=True)
    email_contato = Column(String(255), nullable=True)
    telefone_contato = Column(String(20), nullable=True)
    comprovante_obrigatorio = Column(Boolean, default=True, nullable=False, server_default='1')
    recaptcha_site_key = Column(String(255), nullable=True)
    recaptcha_secret_key = Column(String(255), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<Sindicato(id={self.id}, nome_fantasia={self.nome_fantasia})>"

