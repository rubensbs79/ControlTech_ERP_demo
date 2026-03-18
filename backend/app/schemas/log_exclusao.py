from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime
from decimal import Decimal


class LogExclusaoBase(BaseModel):
    tipo_registro: str
    registro_id: int
    dados_registro: Optional[str] = None
    valor: Optional[Decimal] = None
    data_registro: Optional[date] = None
    motivo: Optional[str] = None
    restaurado: Optional[bool] = False
    restaurado_por: Optional[int] = None
    data_restauracao: Optional[datetime] = None


class LogExclusaoCreate(LogExclusaoBase):
    pass


class UsuarioSimple(BaseModel):
    id: int
    nome: str
    
    class Config:
        from_attributes = True


class LogExclusaoResponse(LogExclusaoBase):
    id: int
    excluido_por: int
    created_at: datetime
    excluidor: Optional[UsuarioSimple] = None
    restaurador: Optional[UsuarioSimple] = None

    class Config:
        from_attributes = True

