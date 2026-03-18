from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.schemas.tipo_usuario import TipoUsuarioResponse
from app.schemas.recurso import RecursoResponse


class PermissaoBase(BaseModel):
    tipo_usuario_id: int
    recurso_id: int
    pode_visualizar: bool = True
    pode_criar: bool = False
    pode_editar: bool = False
    pode_excluir: bool = False


class PermissaoCreate(PermissaoBase):
    pass


class PermissaoUpdate(BaseModel):
    pode_visualizar: Optional[bool] = None
    pode_criar: Optional[bool] = None
    pode_editar: Optional[bool] = None
    pode_excluir: Optional[bool] = None


class PermissaoResponse(PermissaoBase):
    id: int
    tipo_usuario: Optional[TipoUsuarioResponse] = None
    recurso: Optional[RecursoResponse] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True






