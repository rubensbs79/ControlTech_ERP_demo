from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class CategoriaContribuicao(Base):
    __tablename__ = "categorias_contribuicao"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    descricao = Column(Text)
    ativo = Column(Boolean, default=True)
    empresa_id = Column(Integer, ForeignKey("empresa.id", ondelete="CASCADE"), nullable=True, index=True)

    # Relacionamentos
    contribuicoes = relationship("Contribuicao", back_populates="categoria")
    empresa = relationship(
        "Sindicato",
        foreign_keys=[empresa_id],
        lazy="select"
    )

    def __repr__(self):
        return f"<CategoriaContribuicao(id={self.id}, nome={self.nome})>"






