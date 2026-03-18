from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, List, Any
from datetime import date, datetime
from decimal import Decimal


class CampanhaEventoBase(BaseModel):
    nome: str = Field(..., min_length=1, max_length=255)
    descricao: Optional[str] = None
    data_inicio: date
    data_fim: Optional[date] = None
    valor_padrao: Optional[Decimal] = Field(None, ge=0)
    meta_valor: Optional[Decimal] = Field(None, ge=0)
    mostrar_progresso_meta: Optional[bool] = False
    bloquear_quando_meta_atingida: Optional[bool] = False
    categoria: Optional[List[int]] = None  # Lista de IDs de categorias
    
    @field_validator('data_fim', mode='before')
    @classmethod
    def converter_data_fim_vazia(cls, v: Any) -> Optional[date]:
        """Converter string vazia em None para data_fim"""
        if v is None or v == '' or (isinstance(v, str) and v.strip() == ''):
            return None
        if isinstance(v, str):
            try:
                return date.fromisoformat(v)
            except (ValueError, TypeError):
                return None
        return v


class CampanhaEventoCreate(CampanhaEventoBase):
    empresa_id: Optional[int] = None  # Opcional: se None, backend usa empresa do usuário
    slug: Optional[str] = None
    link_token: Optional[str] = None


class CampanhaEventoUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=1, max_length=255)
    descricao: Optional[str] = None
    data_inicio: Optional[date] = None
    data_fim: Optional[date] = None
    valor_padrao: Optional[Decimal] = Field(None, ge=0)
    meta_valor: Optional[Decimal] = Field(None, ge=0)
    mostrar_progresso_meta: Optional[bool] = None
    bloquear_quando_meta_atingida: Optional[bool] = None
    categoria: Optional[List[int]] = None
    slug: Optional[str] = None
    link_token: Optional[str] = None


class CampanhaEventoSimple(BaseModel):
    id: int
    nome: str
    # Alguns registros antigos podem ter is_padrao = NULL no banco,
    # por isso permitimos None aqui e tratamos como False no frontend.
    is_padrao: Optional[bool] = False

    class Config:
        from_attributes = True


class CampanhaEventoResponse(CampanhaEventoBase):
    id: int
    status: str
    empresa_id: int
    # Permitir None vindo do banco e tratar como False
    is_padrao: Optional[bool] = False
    slug: Optional[str] = None
    link_token: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

    @field_validator('categoria', mode='before')
    @classmethod
    def converter_categoria_para_ids(cls, v: Any) -> Optional[List[int]]:
        """Converter categoria de objetos/dicts para lista de IDs"""
        if v is None:
            return None
        
        if isinstance(v, list):
            if len(v) == 0:
                return None
            
            # Se já for lista de inteiros, retornar como está
            if isinstance(v[0], int):
                return v
            
            # Se for lista de dicts, extrair IDs
            if isinstance(v[0], dict):
                ids = []
                for item in v:
                    if isinstance(item, dict) and 'id' in item:
                        ids.append(item['id'])
                    elif isinstance(item, int):
                        ids.append(item)
                return ids if ids else None
            
            # Se for lista de objetos com atributo id
            if hasattr(v[0], 'id'):
                return [getattr(item, 'id') for item in v if hasattr(item, 'id')]
        
        return v

