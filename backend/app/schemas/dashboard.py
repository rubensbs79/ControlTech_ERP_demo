from pydantic import BaseModel
from typing import List
from decimal import Decimal
from datetime import date


class DashboardMetricas(BaseModel):
    total_arrecadado: Decimal
    total_pendente: Decimal
    total_aprovado: Decimal
    total_reprovado: Decimal
    quantidade_contribuicoes: int
    total_despesas: Decimal
    quantidade_despesas: int
    saldo_financeiro: Decimal  # Contribuições aprovadas - Despesas


class GraficoMensalItem(BaseModel):
    mes: str
    valor: Decimal


class GraficoMensal(BaseModel):
    dados: List[GraficoMensalItem]


class GraficoCategoriaItem(BaseModel):
    categoria: str
    valor: Decimal
    quantidade: int


class GraficoCategoria(BaseModel):
    dados: List[GraficoCategoriaItem]


class GraficoStatusItem(BaseModel):
    status: str
    quantidade: int
    valor: Decimal


class GraficoStatus(BaseModel):
    dados: List[GraficoStatusItem]

