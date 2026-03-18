from pydantic import BaseModel
from typing import List, Optional
from datetime import date


class AniversarianteItem(BaseModel):
    id: int
    nome: str
    data_nascimento: date
    dia_aniversario: int
    idade_completar: int
    classe_nome: Optional[str] = None
    email: str
    telefone: str

    class Config:
        from_attributes = True


class RelatorioAniversariantes(BaseModel):
    mes: int
    ano: int
    mes_nome: str
    total_aniversariantes: int
    aniversariantes: List[AniversarianteItem]
    empresa_nome: Optional[str] = None



