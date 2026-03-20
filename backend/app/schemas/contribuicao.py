from pydantic import BaseModel, Field, model_validator
from typing import Optional
from datetime import date, datetime
from decimal import Decimal
from app.models.contribuicao import StatusContribuicao


class ContribuicaoBase(BaseModel):
    categoria_id: int
    valor: Decimal = Field(..., gt=0)
    data_pagamento: date
    campanha_evento_id: Optional[int] = None


class ContribuicaoCreate(ContribuicaoBase):
    observacoes: Optional[str] = None


class ContribuicaoUpdate(BaseModel):
    categoria_id: Optional[int] = None
    valor: Optional[Decimal] = Field(None, gt=0)
    data_pagamento: Optional[date] = None
    observacoes: Optional[str] = None
    campanha_evento_id: Optional[int] = None


class ContribuicaoConciliar(BaseModel):
    status: StatusContribuicao = Field(..., description="Status: aprovado ou reprovado")
    observacoes: Optional[str] = Field(default=None, description="Obrigatória ao reprovar")
    """Parcela existente para vincular e baixar (se a contribuição ainda não tiver vínculo)."""
    conta_receber_id: Optional[int] = None
    """Se não houver vínculo e nenhuma parcela selecionada, cria título 1/1 e baixa."""
    criar_novo_titulo_contas_receber: bool = False
    """Aprovar sem movimentar contas a receber (fluxo antigo)."""
    omitir_movimentacao_contas_receber: bool = False

    @model_validator(mode="after")
    def validate_observacoes_reprovacao(self):
        if self.status == StatusContribuicao.REPROVADO and not (self.observacoes and str(self.observacoes).strip()):
            raise ValueError("Observações são obrigatórias ao reprovar uma contribuição")
        return self


class UsuarioSimple(BaseModel):
    id: int
    nome: str
    
    class Config:
        from_attributes = True


class CategoriaSimple(BaseModel):
    id: int
    nome: str
    
    class Config:
        from_attributes = True


class CampanhaEventoSimple(BaseModel):
    id: int
    nome: str
    is_padrao: bool
    
    class Config:
        from_attributes = True


class ContaReceberVinculoResumo(BaseModel):
    """Resumo da parcela vinculada (exibição na contribuição)."""

    id: int
    documento_numero: str
    parcela_numero: int
    total_parcelas: int
    data_vencimento: date

    class Config:
        from_attributes = True


class ContribuicaoResponse(ContribuicaoBase):
    id: int
    usuario_id: int
    status: str  # String ao invés de Enum para compatibilidade
    comprovante_path: Optional[str] = None
    comprovante_nome: Optional[str] = None
    observacoes: Optional[str] = None
    conciliado_por: Optional[int] = None
    data_conciliacao: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    usuario: Optional[UsuarioSimple] = None
    categoria: Optional[CategoriaSimple] = None
    campanha_evento: Optional[CampanhaEventoSimple] = None
    conta_receber_id: Optional[int] = None
    conta_receber: Optional[ContaReceberVinculoResumo] = None

    class Config:
        from_attributes = True


class ContaReceberVinculoOpcao(BaseModel):
    """Parcela em aberto elegível para vincular à nova contribuição."""

    id: int
    documento_numero: str
    parcelamento_grupo_id: str
    parcela_numero: int
    total_parcelas: int
    data_vencimento: date
    valor_aberto: Decimal
    valor_final: Decimal
    campanha_evento_id: Optional[int] = None

    class Config:
        from_attributes = True
