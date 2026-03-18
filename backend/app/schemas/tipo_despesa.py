from pydantic import BaseModel, Field
from typing import Optional


class TipoDespesaBase(BaseModel):
    nome: str = Field(..., min_length=1, max_length=100)
    descricao: Optional[str] = None


class TipoDespesaCreate(TipoDespesaBase):
    pass


class TipoDespesaUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=1, max_length=100)
    descricao: Optional[str] = None
    ativo: Optional[bool] = None


class TipoDespesaResponse(TipoDespesaBase):
    id: int
    ativo: bool

    class Config:
        from_attributes = True






