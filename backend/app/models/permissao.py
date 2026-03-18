from sqlalchemy import Column, Integer, String, Boolean, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Permissao(Base):
    __tablename__ = "permissoes"

    id = Column(Integer, primary_key=True, index=True)
    tipo_usuario_id = Column(Integer, ForeignKey("tipos_usuario.id", ondelete="CASCADE"), nullable=False, index=True)
    recurso_id = Column(Integer, ForeignKey("recursos.id", ondelete="CASCADE"), nullable=False, index=True)
    pode_visualizar = Column(Boolean, default=True)
    pode_criar = Column(Boolean, default=False)
    pode_editar = Column(Boolean, default=False)
    pode_excluir = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relacionamentos
    tipo_usuario = relationship("TipoUsuario", back_populates="permissoes")
    recurso = relationship("Recurso", back_populates="permissoes")

    def __repr__(self):
        return f"<Permissao(id={self.id}, tipo_usuario_id={self.tipo_usuario_id}, recurso_id={self.recurso_id})>"

