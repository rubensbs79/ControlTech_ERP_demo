from sqlalchemy import Column, Integer, String, TIMESTAMP
from sqlalchemy.sql import func
from app.core.database import Base


class ConfiguracaoSistema(Base):
    __tablename__ = "configuracao_sistema"

    id = Column(Integer, primary_key=True, index=True, default=1)
    logomarca_login_path = Column(String(500), nullable=True)
    titulo_sistema = Column(String(255), nullable=True, default='ERP Sindicato')
    tempo_sessao_minutos = Column(Integer, nullable=False, default=5)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<ConfiguracaoSistema(id={self.id}, titulo_sistema={self.titulo_sistema})>"


