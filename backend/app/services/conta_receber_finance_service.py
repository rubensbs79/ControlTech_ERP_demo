"""
Operações de contas a receber reutilizáveis (ex.: conciliação de contribuição).
"""
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional
from uuid import uuid4

from sqlalchemy.orm import Session

from app.models.campanha_evento import CampanhaEvento
from app.models.conta_receber import ContaReceber
from app.models.recebimento_conta_receber import RecebimentoContaReceber
from app.models.usuario import Usuario


def _q2(value: Decimal) -> Decimal:
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def compute_situacao_conta(conta: ContaReceber) -> str:
    aberto = _q2(Decimal(conta.valor_aberto if conta.valor_aberto is not None else 0))
    if aberto <= Decimal("0.00"):
        return "Liquidada"
    final = _q2(
        Decimal(
            conta.valor_final
            if conta.valor_final is not None
            else (conta.valor_original if conta.valor_original is not None else 0)
        )
    )
    if aberto < final:
        return "parcial"
    if conta.data_vencimento and conta.data_vencimento < date.today():
        return "vencido"
    return "pendente"


def registrar_recebimento_na_conta(
    db: Session,
    conta: ContaReceber,
    valor_recebido: Decimal,
    data_recebimento: date,
    criado_por: int,
    observacao: Optional[str] = None,
) -> ContaReceber:
    """Aplica baixa (recebimento) na parcela; atualiza valor_aberto e situação."""
    aberto = _q2(Decimal(conta.valor_aberto or 0))
    if aberto <= Decimal("0.00"):
        return conta
    vr = _q2(valor_recebido)
    if vr > aberto + Decimal("0.02"):
        vr = aberto
    if vr <= Decimal("0.00"):
        return conta

    rec = RecebimentoContaReceber(
        conta_receber_id=conta.id,
        forma_pagamento_id=None,
        data_recebimento=data_recebimento,
        valor_recebido=vr,
        observacao=observacao,
        criado_por=criado_por,
    )
    db.add(rec)
    novo_aberto = _q2(aberto - vr)
    if novo_aberto < Decimal("0.00"):
        novo_aberto = Decimal("0.00")
    conta.valor_aberto = novo_aberto
    conta.situacao_financeira = compute_situacao_conta(conta)
    db.flush()
    return conta


def criar_conta_receber_uma_parcela(
    db: Session,
    empresa_id: int,
    cliente_usuario_id: int,
    campanha_evento_id: Optional[int],
    valor_total: Decimal,
    data_emissao: date,
    primeiro_vencimento: date,
    observacao: Optional[str] = None,
) -> ContaReceber:
    """Cria um único título (1/1) sem commit."""
    valor_total = _q2(valor_total)
    if valor_total <= Decimal("0.00"):
        raise ValueError("valor_total deve ser > 0")

    grupo_id = uuid4().hex[:12].upper()
    base_doc = f"DOC-{date.today().strftime('%Y%m%d')}"
    ultimo = (
        db.query(ContaReceber)
        .filter(
            ContaReceber.empresa_id == empresa_id,
            ContaReceber.documento_numero.like(f"{base_doc}%"),
        )
        .count()
    )
    documento_numero = f"{base_doc}-{ultimo + 1:04d}"

    conta = ContaReceber(
        empresa_id=empresa_id,
        cliente_usuario_id=cliente_usuario_id,
        campanha_evento_id=campanha_evento_id,
        documento_numero=documento_numero,
        parcelamento_grupo_id=grupo_id,
        parcela_numero=1,
        total_parcelas=1,
        data_emissao=data_emissao,
        data_vencimento=primeiro_vencimento,
        valor_original=valor_total,
        valor_encargos=Decimal("0.00"),
        valor_desconto=Decimal("0.00"),
        valor_final=valor_total,
        valor_aberto=valor_total,
        status_operacional="ativo",
        situacao_financeira="pendente",
        observacao=observacao,
    )
    db.add(conta)
    db.flush()
    return conta


def usuario_elegivel_cliente_financeiro(u: Usuario) -> bool:
    if getattr(u, "is_master", False):
        return False
    t = (u.tipo_usuario_str or "").lower()
    if t == "master":
        return False
    return True
