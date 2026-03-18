from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class RecursoBase(BaseModel):
    codigo: str = Field(..., min_length=2, max_length=100)
    nome: str = Field(..., min_length=2, max_length=255)
    descricao: Optional[str] = None
    ativo: bool = True


class RecursoCreate(RecursoBase):
    pass


class RecursoUpdate(BaseModel):
    codigo: Optional[str] = Field(None, min_length=2, max_length=100)
    nome: Optional[str] = Field(None, min_length=2, max_length=255)
    descricao: Optional[str] = None
    ativo: Optional[bool] = None


class RecursoResponse(RecursoBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True






