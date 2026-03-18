from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class LogAlteracao(Base):
    __tablename__ = "logs_alteracao"

    id = Column(Integer, primary_key=True, index=True)
    tipo_registro = Column(String(50), nullable=False)  # 'contribuicao' ou 'despesa'
    registro_id = Column(Integer, nullable=False, index=True)  # ID do registro alterado
    alterado_por = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    
    # Campo alterado e valores (antes e depois)
    campo_alterado = Column(String(100), nullable=False)  # Ex: 'categoria_id', 'campanha_evento_id'
    valor_anterior = Column(Text, nullable=True)  # JSON string ou valor direto
    valor_novo = Column(Text, nullable=True)  # JSON string ou valor direto
    valor_anterior_label = Column(String(500), nullable=True)  # Nome amigável do valor anterior
    valor_novo_label = Column(String(500), nullable=True)  # Nome amigável do valor novo
    
    # Informações adicionais
    motivo = Column(Text, nullable=True)  # Motivo da alteração (opcional)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relacionamentos
    alterador = relationship("Usuario", foreign_keys=[alterado_por], post_update=True)

    def __repr__(self):
        return f"<LogAlteracao(id={self.id}, tipo={self.tipo_registro}, registro_id={self.registro_id}, campo={self.campo_alterado})>"





