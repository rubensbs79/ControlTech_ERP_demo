from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, Field


class ContaReceberCreate(BaseModel):
    cliente_usuario_id: int = Field(ge=1, description="Usuário devedor/cliente (obrigatório)")
    empresa_id: Optional[int] = Field(
        None,
        description="Obrigatório para usuário master: ID da empresa selecionada no sistema (barra superior).",
    )
    campanha_evento_id: Optional[int] = None
    data_emissao: date
    primeiro_vencimento: date
    quantidade_parcelas: int = Field(ge=1, le=120)
    valor_total: Decimal = Field(gt=0)
    juros_valor: Decimal = Decimal("0")
    multa_valor: Decimal = Decimal("0")
    desconto_valor: Decimal = Decimal("0")
    acrescimo_valor: Decimal = Decimal("0")
    observacao: Optional[str] = None


class RecebimentoCreate(BaseModel):
    forma_pagamento_id: Optional[int] = None
    data_recebimento: date
    valor_recebido: Decimal = Field(gt=0)
    observacao: Optional[str] = None


class RenegociacaoCreate(BaseModel):
    novo_primeiro_vencimento: date
    quantidade_parcelas: int = Field(ge=1, le=120)
    juros_valor: Decimal = Decimal("0")
    multa_valor: Decimal = Decimal("0")
    desconto_valor: Decimal = Decimal("0")
    acrescimo_valor: Decimal = Decimal("0")
    observacao: Optional[str] = None


class RenegociacaoPreviewParcela(BaseModel):
    parcela_numero: int
    total_parcelas: int
    data_vencimento: date
    valor_original: Decimal
    valor_encargos: Decimal
    valor_desconto: Decimal
    valor_final: Decimal


class RenegociacaoPreviewResponse(BaseModel):
    saldo_total: Decimal
    valor_final_total: Decimal
    parcelas: List[RenegociacaoPreviewParcela]


class RecebimentoResponse(BaseModel):
    id: int
    conta_receber_id: int
    data_recebimento: date
    valor_recebido: Decimal
    forma_pagamento_id: Optional[int] = None
    observacao: Optional[str] = None

    class Config:
        from_attributes = True


class ContaReceberResponse(BaseModel):
    id: int
    empresa_id: int
    cliente_usuario_id: Optional[int] = None
    campanha_evento_id: Optional[int] = None
    documento_numero: str
    parcelamento_grupo_id: str
    parcela_numero: int
    total_parcelas: int
    data_emissao: date
    data_vencimento: date
    valor_original: Optional[Decimal] = None
    valor_encargos: Optional[Decimal] = None
    valor_desconto: Optional[Decimal] = None
    valor_final: Optional[Decimal] = None
    valor_aberto: Optional[Decimal] = None
    status_operacional: Optional[str] = None
    situacao_financeira: Optional[str] = None
    observacao: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
