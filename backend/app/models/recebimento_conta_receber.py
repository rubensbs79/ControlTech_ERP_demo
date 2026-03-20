from sqlalchemy import Column, Integer, Numeric, Date, Text, ForeignKey, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class RecebimentoContaReceber(Base):
    __tablename__ = "recebimentos_contas_receber"

    id = Column(Integer, primary_key=True, index=True)
    conta_receber_id = Column(Integer, ForeignKey("contas_receber.id", ondelete="CASCADE"), nullable=False, index=True)
    forma_pagamento_id = Column(Integer, ForeignKey("formas_pagamento.id", ondelete="SET NULL"), nullable=True)
    data_recebimento = Column(Date, nullable=False)
    valor_recebido = Column(Numeric(10, 2), nullable=False)
    observacao = Column(Text, nullable=True)
    criado_por = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    conta_receber = relationship("ContaReceber", back_populates="recebimentos", lazy="select")
    forma_pagamento = relationship("FormaPagamento", lazy="select")
    usuario = relationship("Usuario", foreign_keys=[criado_por], lazy="select")
