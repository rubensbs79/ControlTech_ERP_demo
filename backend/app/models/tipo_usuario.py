from sqlalchemy import Column, Integer, String, Text, Boolean, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class TipoUsuario(Base):
    __tablename__ = "tipos_usuario"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(50), unique=True, nullable=False, index=True)  # Ex: "admin", "comum", "tesoureiro"
    descricao = Column(Text, nullable=True)
    ativo = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relacionamentos
    permissoes = relationship("Permissao", back_populates="tipo_usuario", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<TipoUsuario(id={self.id}, nome={self.nome})>"

