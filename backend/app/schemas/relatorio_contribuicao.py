from pydantic import BaseModel
from typing import List, Optional, Literal
from decimal import Decimal
from datetime import date


class ContribuicaoAnalitica(BaseModel):
    """Contribuição analítica no relatório"""
    data: date
    usuario: str
    categoria: str
    campanha: Optional[str] = None
    valor: Decimal
    status: str
    documento: Optional[str] = None
    observacoes: Optional[str] = None

    class Config:
        from_attributes = True


class ContribuicaoSinteticaData(BaseModel):
    """Contribuição sintética agrupada por data"""
    data: date
    total: Decimal
    quantidade: int
    valor_medio: Decimal

    class Config:
        from_attributes = True


class ContribuicaoSinteticaCategoria(BaseModel):
    """Contribuição sintética agrupada por categoria"""
    categoria: str
    total: Decimal
    quantidade: int
    valor_medio: Decimal
    percentual: Decimal

    class Config:
        from_attributes = True


class ContribuicaoSinteticaUsuario(BaseModel):
    """Contribuição sintética agrupada por usuário"""
    usuario: str
    usuario_id: int
    total: Decimal
    quantidade: int
    valor_medio: Decimal
    percentual: Decimal

    class Config:
        from_attributes = True


class RelatorioContribuicaoAnalitico(BaseModel):
    """Relatório analítico de contribuições"""
    periodo_inicio: date
    periodo_fim: date
    agrupamento: Literal["cronologico", "categoria", "usuario"]
    contribuicoes: List[ContribuicaoAnalitica]
    total: Decimal
    quantidade: int
    valor_medio: Decimal
    total_por_status: Optional[dict] = None


class RelatorioContribuicaoSintetico(BaseModel):
    """Relatório sintético de contribuições"""
    periodo_inicio: date
    periodo_fim: date
    agrupamento: Literal["cronologico", "categoria", "usuario"]
    dados: List[dict]  # Pode ser List[ContribuicaoSinteticaData], List[ContribuicaoSinteticaCategoria] ou List[ContribuicaoSinteticaUsuario]
    total: Decimal
    quantidade: int
    valor_medio: Decimal
    total_por_status: Optional[dict] = None






