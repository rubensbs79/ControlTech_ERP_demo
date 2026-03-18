from pydantic import BaseModel
from typing import List, Optional, Literal
from decimal import Decimal
from datetime import date


class MovimentacaoAnalitica(BaseModel):
    """Movimentação analítica do livro caixa"""
    data: date
    tipo: Literal["receita", "despesa"]
    descricao: str
    documento: Optional[str] = None
    entrada: Optional[Decimal] = None  # Para receitas
    saida: Optional[Decimal] = None    # Para despesas
    saldo_diario: Decimal
    referencia_id: Optional[int] = None  # ID da contribuição ou despesa
    categoria: Optional[str] = None      # Nome da categoria/tipo

    class Config:
        from_attributes = True


class MovimentacaoSintetica(BaseModel):
    """Movimentação sintética do livro caixa (agrupada por data)"""
    data: date
    total_entradas: Decimal
    total_saidas: Decimal
    saldo_diario: Decimal
    quantidade_entradas: int
    quantidade_saidas: int

    class Config:
        from_attributes = True


class FechamentoDiario(BaseModel):
    """Fechamento diário do livro caixa"""
    data: date
    saldo_inicial: Decimal
    total_entradas: Decimal
    total_saidas: Decimal
    saldo_final: Decimal
    quantidade_movimentacoes: int


class FechamentoMensal(BaseModel):
    """Fechamento mensal do livro caixa"""
    mes: str  # "MM/YYYY"
    saldo_inicial: Decimal
    total_entradas: Decimal
    total_saidas: Decimal
    saldo_final: Decimal
    quantidade_movimentacoes: int


class FechamentoAnual(BaseModel):
    """Fechamento anual do livro caixa"""
    ano: int
    saldo_inicial: Decimal
    total_entradas: Decimal
    total_saidas: Decimal
    saldo_final: Decimal
    quantidade_movimentacoes: int


class TotalizadorCampanha(BaseModel):
    """Totalizador por campanha/evento"""
    campanha_id: Optional[int] = None
    campanha_nome: Optional[str] = None
    total_entradas: Decimal
    total_saidas: Decimal
    saldo: Decimal
    quantidade_entradas: int
    quantidade_saidas: int


class LivroCaixaAnalitico(BaseModel):
    """Livro caixa analítico com todas as movimentações"""
    periodo_inicio: date
    periodo_fim: date
    saldo_inicial: Decimal
    movimentacoes: List[MovimentacaoAnalitica]
    saldo_final: Decimal
    total_entradas: Decimal
    total_saidas: Decimal
    fechamento_diario: Optional[List[FechamentoDiario]] = None
    fechamento_mensal: Optional[List[FechamentoMensal]] = None
    fechamento_anual: Optional[List[FechamentoAnual]] = None
    totalizadores_por_campanha: Optional[List[TotalizadorCampanha]] = None


class LivroCaixaSintetico(BaseModel):
    """Livro caixa sintético com movimentações agrupadas por data"""
    periodo_inicio: date
    periodo_fim: date
    saldo_inicial: Decimal
    movimentacoes: List[MovimentacaoSintetica]
    saldo_final: Decimal
    total_entradas: Decimal
    total_saidas: Decimal
    fechamento_diario: Optional[List[FechamentoDiario]] = None
    fechamento_mensal: Optional[List[FechamentoMensal]] = None
    fechamento_anual: Optional[List[FechamentoAnual]] = None
    totalizadores_por_campanha: Optional[List[TotalizadorCampanha]] = None






