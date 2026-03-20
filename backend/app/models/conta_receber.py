from sqlalchemy import Column, Integer, Numeric, Date, String, Text, ForeignKey, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class ContaReceber(Base):
    __tablename__ = "contas_receber"

    id = Column(Integer, primary_key=True, index=True)
    empresa_id = Column(Integer, ForeignKey("empresa.id", ondelete="CASCADE"), nullable=False, index=True)
    cliente_usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True, index=True)
    campanha_evento_id = Column(Integer, ForeignKey("campanhas_eventos.id", ondelete="SET NULL"), nullable=True, index=True)
    documento_numero = Column(String(50), nullable=False, index=True)
    parcelamento_grupo_id = Column(String(50), nullable=False, index=True)
    parcela_numero = Column(Integer, nullable=False)
    total_parcelas = Column(Integer, nullable=False)
    data_emissao = Column(Date, nullable=False)
    data_vencimento = Column(Date, nullable=False, index=True)
    valor_original = Column(Numeric(10, 2), nullable=False)
    valor_encargos = Column(Numeric(10, 2), nullable=False, server_default="0.00")
    valor_desconto = Column(Numeric(10, 2), nullable=False, server_default="0.00")
    valor_final = Column(Numeric(10, 2), nullable=False)
    valor_aberto = Column(Numeric(10, 2), nullable=False)
    status_operacional = Column(String(20), nullable=False, server_default="ativo")
    situacao_financeira = Column(String(20), nullable=False, server_default="pendente")
    observacao = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    empresa = relationship("Sindicato", foreign_keys=[empresa_id], lazy="select")
    # Cliente financeiro = mesmo cadastro de usuário (usuarios.id); sem tabela "clientes" separada
    cliente = relationship("Usuario", foreign_keys=[cliente_usuario_id], lazy="select")
    campanha_evento = relationship("CampanhaEvento", foreign_keys=[campanha_evento_id], lazy="select")
    recebimentos = relationship(
        "RecebimentoContaReceber",
        back_populates="conta_receber",
        cascade="all, delete-orphan",
        lazy="select",
    )
    contribuicoes = relationship(
        "Contribuicao",
        back_populates="conta_receber",
        foreign_keys="[Contribuicao.conta_receber_id]",
        lazy="dynamic",
    )
