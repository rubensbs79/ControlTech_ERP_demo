from sqlalchemy import Column, Integer, Numeric, Date, String, Text, Enum, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class StatusContribuicao(str, enum.Enum):
    PENDENTE = "pendente"
    APROVADO = "aprovado"
    REPROVADO = "reprovado"


class Contribuicao(Base):
    __tablename__ = "contribuicoes"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    categoria_id = Column(Integer, ForeignKey("categorias_contribuicao.id"), nullable=False)
    valor = Column(Numeric(10, 2), nullable=False)
    data_pagamento = Column(Date, nullable=False)
    comprovante_path = Column(String(500))
    comprovante_nome = Column(String(255))
    status = Column(String(20), default=StatusContribuicao.PENDENTE.value, server_default='pendente')
    observacoes = Column(Text)
    conciliado_por = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"))
    data_conciliacao = Column(TIMESTAMP)
    empresa_id = Column(Integer, ForeignKey("empresa.id", ondelete="CASCADE"), nullable=True, index=True)
    campanha_evento_id = Column(Integer, ForeignKey("campanhas_eventos.id", ondelete="SET NULL"), nullable=True, index=True)
    forma_pagamento_id = Column(Integer, ForeignKey("formas_pagamento.id", ondelete="SET NULL"), nullable=True)
    conta_receber_id = Column(
        Integer,
        ForeignKey("contas_receber.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relacionamentos
    usuario = relationship("Usuario", foreign_keys=[usuario_id], back_populates="contribuicoes")
    categoria = relationship("CategoriaContribuicao", back_populates="contribuicoes")
    conciliador = relationship("Usuario", foreign_keys=[conciliado_por], back_populates="contribuicoes_conciliadas")
    empresa = relationship(
        "Sindicato",
        foreign_keys=[empresa_id],
        lazy="select"
    )
    campanha_evento = relationship(
        "CampanhaEvento",
        foreign_keys=[campanha_evento_id],
        back_populates="contribuicoes",
        lazy="select"
    )
    forma_pagamento = relationship(
        "FormaPagamento",
        lazy="select"
    )
    conta_receber = relationship(
        "ContaReceber",
        foreign_keys=[conta_receber_id],
        lazy="select",
    )

    def __repr__(self):
        return f"<Contribuicao(id={self.id}, usuario_id={self.usuario_id}, valor={self.valor})>"

