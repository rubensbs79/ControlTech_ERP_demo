from sqlalchemy import Column, Integer, String, Text, Boolean, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship, foreign
from app.core.database import Base


class Classe(Base):
    __tablename__ = "classes"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False, index=True)
    descricao = Column(Text, nullable=True)
    ativo = Column(Boolean, default=True)
    empresa_id = Column(Integer, ForeignKey("empresa.id", ondelete="CASCADE"), nullable=True, index=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relacionamentos
    usuarios = relationship(
        "Usuario", 
        back_populates="classe",
        primaryjoin="Classe.id == foreign(Usuario.classe_id)"
    )
    empresa = relationship(
        "Sindicato",
        foreign_keys=[empresa_id],
        lazy="select"
    )

    def __repr__(self):
        return f"<Classe(id={self.id}, nome={self.nome})>"

