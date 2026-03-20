from sqlalchemy import Column, Integer, String, Text, Boolean, TIMESTAMP, ForeignKey, Date
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship, foreign
import enum
from app.core.database import Base


class TipoUsuario(str, enum.Enum):
    ADMIN = "admin"
    COMUM = "comum"
    MASTER = "master"


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(255), nullable=False)
    cpf = Column(String(18), nullable=False, index=True)
    email = Column(String(255), nullable=False, index=True)
    telefone = Column(String(20), nullable=False)
    endereco = Column(Text, nullable=False)
    data_nascimento = Column(Date, nullable=True)
    senha_hash = Column(String(255), nullable=False)
    tipo_usuario = Column(String(50), default=TipoUsuario.COMUM.value)
    ativo = Column(Boolean, default=True)
    pendente_aprovacao = Column(Boolean, default=False)
    token_recuperacao = Column(String(255), nullable=True)
    token_recuperacao_expira = Column(TIMESTAMP, nullable=True)
    classe_id = Column(Integer, nullable=True)
    empresa_id = Column(Integer, ForeignKey("empresa.id", ondelete="CASCADE"), nullable=True, index=True)
    is_master = Column(Boolean, default=False, index=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relacionamentos
    contribuicoes = relationship(
        "Contribuicao", 
        foreign_keys="[Contribuicao.usuario_id]",
        back_populates="usuario", 
        cascade="all, delete-orphan",
        primaryjoin="Usuario.id == Contribuicao.usuario_id"
    )
    contribuicoes_conciliadas = relationship(
        "Contribuicao", 
        foreign_keys="[Contribuicao.conciliado_por]",
        back_populates="conciliador",
        primaryjoin="Usuario.id == Contribuicao.conciliado_por"
    )
    classe = relationship(
        "Classe", 
        back_populates="usuarios", 
        lazy="select",
        primaryjoin="foreign(Usuario.classe_id) == Classe.id"
    )
    empresa = relationship(
        "Sindicato",
        foreign_keys=[empresa_id],
        lazy="select"
    )
    contas_receber_cliente = relationship(
        "ContaReceber",
        foreign_keys="[ContaReceber.cliente_usuario_id]",
        lazy="select",
    )

    @property
    def tipo_usuario_str(self):
        """Retorna o tipo de usuário como string"""
        return self.tipo_usuario if isinstance(self.tipo_usuario, str) else self.tipo_usuario.value
    
    def __repr__(self):
        return f"<Usuario(id={self.id}, nome={self.nome}, email={self.email})>"

