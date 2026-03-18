from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ConfiguracaoSistemaBase(BaseModel):
    logomarca_login_path: Optional[str] = None
    titulo_sistema: Optional[str] = Field(default='ERP Sindicato', max_length=255)
    tempo_sessao_minutos: Optional[int] = Field(default=5, ge=1, le=60)

    class Config:
        from_attributes = True


class ConfiguracaoSistemaUpdate(BaseModel):
    logomarca_login_path: Optional[str] = None
    titulo_sistema: Optional[str] = Field(None, max_length=255)
    tempo_sessao_minutos: Optional[int] = Field(None, ge=1, le=60)

    class Config:
        from_attributes = True


class ConfiguracaoSistemaResponse(ConfiguracaoSistemaBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


