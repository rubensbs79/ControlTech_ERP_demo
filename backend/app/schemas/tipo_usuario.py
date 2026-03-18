from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class TipoUsuarioBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=50)
    descricao: Optional[str] = None
    ativo: bool = True


class TipoUsuarioCreate(TipoUsuarioBase):
    pass


class TipoUsuarioUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=2, max_length=50)
    descricao: Optional[str] = None
    ativo: Optional[bool] = None


class TipoUsuarioResponse(TipoUsuarioBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True






