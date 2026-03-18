from pydantic import BaseModel
from typing import List, Optional, Literal
from decimal import Decimal
from datetime import date


class DespesaAnalitica(BaseModel):
    """Despesa analítica no relatório"""
    data: date
    tipo: str
    campanha: Optional[str] = None
    valor: Decimal
    lancado_por: Optional[str] = None
    descricao: Optional[str] = None
    documento: Optional[str] = None

    class Config:
        from_attributes = True


class RelatorioDespesaAnalitico(BaseModel):
    """Relatório analítico de despesas"""
    periodo_inicio: date
    periodo_fim: date
    agrupamento: Literal["cronologico", "tipo", "usuario"]
    despesas: List[DespesaAnalitica]
    total: Decimal
    quantidade: int
    valor_medio: Decimal






