from sqlalchemy import Column, Integer, String, Text, Boolean
from sqlalchemy.orm import relationship
from app.core.database import Base


class TipoDespesa(Base):
    __tablename__ = "tipos_despesa"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    descricao = Column(Text)
    ativo = Column(Boolean, default=True)

    # Relacionamentos
    despesas = relationship("Despesa", back_populates="tipo")

    def __repr__(self):
        return f"<TipoDespesa(id={self.id}, nome={self.nome})>"






