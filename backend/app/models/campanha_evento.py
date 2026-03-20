from sqlalchemy import Column, Integer, String, Text, Date, Boolean, Numeric, TIMESTAMP, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class StatusCampanha(str, enum.Enum):
    ATIVA = "ativa"
    ENCERRADA = "encerrada"


class CampanhaEvento(Base):
    __tablename__ = "campanhas_eventos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(255), nullable=False)
    descricao = Column(Text, nullable=True)
    data_inicio = Column(Date, nullable=False)
    data_fim = Column(Date, nullable=True)
    status = Column(String(20), default=StatusCampanha.ATIVA.value, server_default='ativa')
    empresa_id = Column(Integer, ForeignKey("empresa.id", ondelete="CASCADE"), nullable=False, index=True)
    is_padrao = Column(Boolean, default=False, index=True)
    valor_padrao = Column(Numeric(10, 2), nullable=True)
    slug = Column(String(255), nullable=True, unique=True, index=True)
    link_token = Column(String(255), nullable=True, unique=True, index=True)
    meta_valor = Column(Numeric(10, 2), nullable=True)
    mostrar_progresso_meta = Column(Boolean, default=False)
    bloquear_quando_meta_atingida = Column(Boolean, default=False)
    categoria = Column(JSON, nullable=True)  # Array de categorias habilitadas
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relacionamentos
    contribuicoes = relationship("Contribuicao", back_populates="campanha_evento", lazy="dynamic")
    despesas = relationship("Despesa", back_populates="campanha_evento", lazy="dynamic")
    contas_receber = relationship("ContaReceber", foreign_keys="[ContaReceber.campanha_evento_id]", lazy="select")
    empresa = relationship("Sindicato", foreign_keys=[empresa_id], lazy="select")

    @property
    def status_str(self):
        """Retorna o status como string"""
        return self.status if isinstance(self.status, str) else self.status.value

    def __repr__(self):
        return f"<CampanhaEvento(id={self.id}, nome={self.nome}, status={self.status_str})>"


