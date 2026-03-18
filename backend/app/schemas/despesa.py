from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime
from decimal import Decimal
from app.schemas.campanha_evento import CampanhaEventoSimple


class DespesaBase(BaseModel):
    tipo_id: int
    valor: Decimal = Field(..., gt=0)
    data_pagamento: date
    descricao: Optional[str] = None
    campanha_evento_id: Optional[int] = None


class DespesaCreate(DespesaBase):
    pass


class DespesaUpdate(BaseModel):
    tipo_id: Optional[int] = None
    valor: Optional[Decimal] = Field(None, gt=0)
    data_pagamento: Optional[date] = None
    descricao: Optional[str] = None
    campanha_evento_id: Optional[int] = None


class TipoDespesaSimple(BaseModel):
    id: int
    nome: str
    
    class Config:
        from_attributes = True


class UsuarioSimple(BaseModel):
    id: int
    nome: str
    
    class Config:
        from_attributes = True


class DespesaResponse(DespesaBase):
    id: int
    comprovante_path: Optional[str] = None
    comprovante_nome: Optional[str] = None
    lancado_por: int
    created_at: datetime
    updated_at: datetime
    tipo: Optional[TipoDespesaSimple] = None
    lancador: Optional[UsuarioSimple] = None
    campanha_evento: Optional[CampanhaEventoSimple] = None

    class Config:
        from_attributes = True






