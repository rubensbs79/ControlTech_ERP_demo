from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, ForeignKey, Numeric, Date, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class LogExclusao(Base):
    __tablename__ = "logs_exclusao"

    id = Column(Integer, primary_key=True, index=True)
    tipo_registro = Column(String(50), nullable=False)  # 'contribuicao' ou 'despesa'
    registro_id = Column(Integer, nullable=False)  # ID do registro excluído
    excluido_por = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    
    # Dados do registro excluído (snapshot antes da exclusão)
    dados_registro = Column(Text)  # JSON string com os dados completos
    valor = Column(Numeric(10, 2))  # Para facilitar consultas
    data_registro = Column(Date)  # Data original do registro
    
    # Informações adicionais
    motivo = Column(Text)  # Motivo da exclusão (opcional)
    restaurado = Column(Boolean, default=False)  # Indica se foi restaurado
    restaurado_por = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    data_restauracao = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relacionamentos
    excluidor = relationship("Usuario", foreign_keys=[excluido_por], post_update=True)
    restaurador = relationship("Usuario", foreign_keys=[restaurado_por], post_update=True)

    def __repr__(self):
        return f"<LogExclusao(id={self.id}, tipo={self.tipo_registro}, registro_id={self.registro_id})>"

