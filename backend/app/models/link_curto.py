from sqlalchemy import Column, Integer, String, TIMESTAMP, ForeignKey, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class LinkCurto(Base):
    __tablename__ = "links_curtos"

    id = Column(Integer, primary_key=True, index=True)
    # Código curto (tamanho configurável no backend; usamos 32 caracteres por segurança)
    codigo = Column(String(64), unique=True, nullable=False, index=True)
    campanha_id = Column(Integer, ForeignKey("campanhas_eventos.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relacionamento
    campanha = relationship("CampanhaEvento", foreign_keys=[campanha_id], lazy="select")

    __table_args__ = (
        UniqueConstraint('codigo', name='uq_link_curto_codigo'),
    )

    def __repr__(self):
        return f"<LinkCurto(id={self.id}, codigo={self.codigo}, campanha_id={self.campanha_id})>"
