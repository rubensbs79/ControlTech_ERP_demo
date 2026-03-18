from sqlalchemy import Column, Integer, Numeric, Date, String, Text, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Despesa(Base):
    __tablename__ = "despesas"

    id = Column(Integer, primary_key=True, index=True)
    tipo_id = Column(Integer, ForeignKey("tipos_despesa.id"), nullable=False)
    valor = Column(Numeric(10, 2), nullable=False)
    data_pagamento = Column(Date, nullable=False)
    descricao = Column(Text)
    comprovante_path = Column(String(500))
    comprovante_nome = Column(String(255))
    lancado_por = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    empresa_id = Column(Integer, ForeignKey("empresa.id", ondelete="CASCADE"), nullable=True, index=True)
    campanha_evento_id = Column(Integer, ForeignKey("campanhas_eventos.id", ondelete="SET NULL"), nullable=True, index=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relacionamentos
    tipo = relationship("TipoDespesa", back_populates="despesas")
    lancador = relationship("Usuario", foreign_keys=[lancado_por])
    empresa = relationship(
        "Sindicato",
        foreign_keys=[empresa_id],
        lazy="select"
    )
    campanha_evento = relationship(
        "CampanhaEvento",
        foreign_keys=[campanha_evento_id],
        back_populates="despesas",
        lazy="select"
    )

    def __repr__(self):
        return f"<Despesa(id={self.id}, tipo_id={self.tipo_id}, valor={self.valor})>"

