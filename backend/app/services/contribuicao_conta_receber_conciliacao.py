"""
Integração entre conciliação de contribuição e contas a receber (baixa / novo título).
"""
from datetime import date
from decimal import Decimal
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.contribuicao import Contribuicao
from app.models.conta_receber import ContaReceber
from app.models.usuario import Usuario
from app.services.conta_receber_finance_service import (
    criar_conta_receber_uma_parcela,
    criar_conta_receber_multiplas_parcelas,
    registrar_recebimento_na_conta,
    usuario_elegivel_cliente_financeiro,
)


def _q2(value: Decimal) -> Decimal:
    from decimal import ROUND_HALF_UP

    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def resolver_e_baixar_conta_receber_na_conciliacao(
    db: Session,
    contribuicao: Contribuicao,
    conta_receber_id_body: Optional[int],
    criar_novo_titulo: bool,
    omitir_movimentacao: bool,
    current_user: Usuario,
    recorrencia_ativa: bool = False,
    total_parcelas_titulo: int = 1,
    vencimentos_demais_parcelas: Optional[List[date]] = None,
) -> Optional[str]:
    """
    Vincula (se necessário), cria título único (se necessário) e registra recebimento.
    Retorna texto para o recibo ou None se omitido.
    """
    if omitir_movimentacao:
        return None

    empresa_id = contribuicao.empresa_id
    if not empresa_id:
        raise HTTPException(
            status_code=400,
            detail="Contribuição sem empresa; não é possível movimentar contas a receber.",
        )

    uid = contribuicao.usuario_id
    u = db.query(Usuario).filter(Usuario.id == uid).first()
    if not u:
        raise HTTPException(status_code=400, detail="Usuário da contribuição não encontrado")
    if not usuario_elegivel_cliente_financeiro(u):
        raise HTTPException(
            status_code=400,
            detail="Não é possível movimentar contas a receber para este perfil de usuário.",
        )

    campanha_id = contribuicao.campanha_evento_id
    valor_contrib = _q2(Decimal(contribuicao.valor or 0))
    data_pg = contribuicao.data_pagamento
    if not data_pg:
        raise HTTPException(status_code=400, detail="Contribuição sem data de pagamento")

    target_conta: Optional[ContaReceber] = None

    # 1) Já vinculado na contribuição
    if contribuicao.conta_receber_id:
        target_conta = (
            db.query(ContaReceber).filter(ContaReceber.id == contribuicao.conta_receber_id).first()
        )
        if not target_conta:
            raise HTTPException(status_code=400, detail="Parcela vinculada à contribuição não encontrada")
        aberto_v = _q2(Decimal(target_conta.valor_aberto or 0))
        if aberto_v <= Decimal("0.00"):
            raise HTTPException(
                status_code=400,
                detail="A parcela vinculada à contribuição já está liquidada (sem saldo em aberto).",
            )
        if valor_contrib > aberto_v + Decimal("0.02"):
            raise HTTPException(
                status_code=400,
                detail=f"Valor da contribuição (R$ {valor_contrib}) é maior que o saldo em aberto (R$ {aberto_v}).",
            )

    # 2) Vincular a parcela informada na conciliação
    elif conta_receber_id_body is not None:
        cr = db.query(ContaReceber).filter(ContaReceber.id == conta_receber_id_body).first()
        if not cr:
            raise HTTPException(status_code=404, detail="Parcela (conta a receber) não encontrada")
        if cr.cliente_usuario_id != uid:
            raise HTTPException(status_code=400, detail="A parcela não pertence ao contribuinte desta contribuição")
        if int(cr.empresa_id) != int(empresa_id):
            raise HTTPException(status_code=400, detail="A parcela não pertence à mesma empresa da contribuição")
        if campanha_id is not None and cr.campanha_evento_id is not None:
            if int(cr.campanha_evento_id) != int(campanha_id):
                raise HTTPException(
                    status_code=400,
                    detail="A parcela deve ser da mesma campanha/evento da contribuição.",
                )
        if cr.status_operacional != "ativo":
            raise HTTPException(status_code=400, detail="Esta parcela não está ativa")
        aberto = _q2(Decimal(cr.valor_aberto or 0))
        if aberto <= Decimal("0.00"):
            raise HTTPException(status_code=400, detail="Esta parcela não possui saldo em aberto")
        if valor_contrib > aberto + Decimal("0.02"):
            raise HTTPException(
                status_code=400,
                detail=f"Valor da contribuição (R$ {valor_contrib}) é maior que o saldo em aberto (R$ {aberto}).",
            )
        contribuicao.conta_receber_id = cr.id
        target_conta = cr

    # 3) Criar título (1 ou N parcelas)
    elif criar_novo_titulo:
        if campanha_id is None:
            raise HTTPException(
                status_code=400,
                detail="Defina a campanha/evento na contribuição para gerar um novo título.",
            )
        demais = list(vencimentos_demais_parcelas or [])
        if recorrencia_ativa and total_parcelas_titulo >= 2:
            if len(demais) != total_parcelas_titulo - 1:
                raise HTTPException(
                    status_code=400,
                    detail="Inconsistência entre total de parcelas e vencimentos informados.",
                )
            for v in demais:
                if v < data_pg:
                    raise HTTPException(
                        status_code=400,
                        detail="Cada vencimento futuro deve ser >= à data de pagamento da contribuição.",
                    )
            vencimentos_completos = [data_pg] + demais
            obs = f"Gerado na conciliação da contribuição #{contribuicao.id} (recorrente {total_parcelas_titulo} parcelas)"
            target_conta = criar_conta_receber_multiplas_parcelas(
                db=db,
                empresa_id=int(empresa_id),
                cliente_usuario_id=uid,
                campanha_evento_id=int(campanha_id),
                valor_parcela=valor_contrib,
                data_emissao=date.today(),
                vencimentos=vencimentos_completos,
                observacao=obs,
            )
            contribuicao.conta_receber_id = target_conta.id
        else:
            obs = f"Gerado na conciliação da contribuição #{contribuicao.id}"
            target_conta = criar_conta_receber_uma_parcela(
                db=db,
                empresa_id=int(empresa_id),
                cliente_usuario_id=uid,
                campanha_evento_id=int(campanha_id),
                valor_total=valor_contrib,
                data_emissao=date.today(),
                primeiro_vencimento=data_pg,
                observacao=obs,
            )
            contribuicao.conta_receber_id = target_conta.id
    else:
        raise HTTPException(
            status_code=400,
            detail="Para aprovar: selecione uma parcela em aberto ou marque a criação de novo título.",
        )

    if not target_conta:
        raise HTTPException(status_code=500, detail="Falha ao resolver conta a receber")

    obs_rec = f"Conciliação contribuição #{contribuicao.id}"
    registrar_recebimento_na_conta(
        db=db,
        conta=target_conta,
        valor_recebido=valor_contrib,
        data_recebimento=data_pg,
        criado_por=current_user.id,
        observacao=obs_rec,
    )

    db.refresh(target_conta)
    return texto_referencia_recibo_para_conta(target_conta)


def texto_referencia_recibo_para_conta(conta: ContaReceber) -> str:
    """Texto único para PDF de recibo e e-mail."""
    doc = conta.documento_numero
    p = conta.parcela_numero
    t = conta.total_parcelas
    return f"Conta a receber {doc}, parcela {p}/{t}. Baixa registrada na conciliação."


def texto_referencia_recibo_para_contribuicao(
    contribuicao: Contribuicao,
    db: Session,
) -> Optional[str]:
    """Texto para PDF do recibo quando já existe parcela vinculada (ex.: download)."""
    if not contribuicao.conta_receber_id:
        return None
    cr = getattr(contribuicao, "conta_receber", None)
    if cr is None:
        cr = db.query(ContaReceber).filter(ContaReceber.id == contribuicao.conta_receber_id).first()
    if not cr:
        return None
    return texto_referencia_recibo_para_conta(cr)
