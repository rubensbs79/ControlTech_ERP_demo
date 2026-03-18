from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ClasseBase(BaseModel):
    nome: str = Field(..., min_length=1, max_length=100)
    descricao: Optional[str] = None


class ClasseCreate(ClasseBase):
    pass


class ClasseUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=1, max_length=100)
    descricao: Optional[str] = None
    ativo: Optional[bool] = None


class ClasseResponse(ClasseBase):
    id: int
    ativo: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True




