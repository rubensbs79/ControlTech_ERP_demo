from sqlalchemy import Column, Integer, String, Text, Boolean, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Recurso(Base):
    __tablename__ = "recursos"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(100), unique=True, nullable=False, index=True)  # Ex: "usuarios", "contribuicoes", "despesas"
    nome = Column(String(255), nullable=False)  # Nome amigável: "Usuários", "Contribuições", etc
    descricao = Column(Text, nullable=True)
    ativo = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relacionamentos
    permissoes = relationship("Permissao", back_populates="recurso", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Recurso(id={self.id}, codigo={self.codigo})>"

