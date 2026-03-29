from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_admin
from app.api.tenant_scope import empresa_id_master_ou_parametro
from app.core.database import get_db
from app.models.campanha_evento import CampanhaEvento
from app.models.conta_receber import ContaReceber
from app.models.recebimento_conta_receber import RecebimentoContaReceber
from app.models.usuario import Usuario
from app.schemas.conta_receber import (
    ContaReceberCreate,
    ContaReceberResponse,
    RecebimentoCreate,
    RecebimentoResponse,
    RenegociacaoCreate,
    RenegociacaoPreviewResponse,
)

router = APIRouter()


def _is_master_user(user: Usuario) -> bool:
    """Master = coluna is_master OU tipo master (string/column), com tolerância a espaços."""
    if getattr(user, "is_master", False):
        return True
    try:
        t = (user.tipo_usuario_str or "").lower().strip()
    except Exception:
        t = ""
    if t == "master":
        return True
    raw = getattr(user, "tipo_usuario", None)
    if isinstance(raw, str) and raw.strip().lower() == "master":
        return True
    return False


def _apply_empresa_scope(query, current_user: Usuario, empresa_id_contexto: Optional[int] = None):
    """
    Tenant da empresa: para não-master, sempre current_user.empresa_id.
    Para master, empresa_id_contexto vindo do front (empresa selecionada na barra).
    """
    if _is_master_user(current_user):
        eid = empresa_id_contexto
    else:
        eid = getattr(current_user, "empresa_id", None)
    if eid is not None:
        return query.filter(ContaReceber.empresa_id == eid)
    return query.filter(ContaReceber.id == -1)


def _usuario_elegivel_cliente_financeiro(u: Usuario) -> bool:
    """Cliente em AR = usuário da empresa; master não pode ser devedor neste fluxo."""
    if getattr(u, "is_master", False):
        return False
    t = (u.tipo_usuario_str or "").lower()
    if t == "master":
        return False
    return True


def _resolve_empresa_id_operacao(
    db: Session, current_user: Usuario, empresa_id_request: Optional[int]
) -> int:
    """Criação de títulos: admin usa empresa do cadastro; master envia empresa_id ou usa a única empresa do sistema."""
    if _is_master_user(current_user):
        eid = empresa_id_master_ou_parametro(db, current_user, empresa_id_request)
        if eid is None:
            raise HTTPException(
                status_code=400,
                detail="Informe empresa_id (empresa selecionada no sistema) para gerar contas a receber.",
            )
        return int(eid)
    eid = getattr(current_user, "empresa_id", None)
    if not eid:
        raise HTTPException(
            status_code=400,
            detail="Usuário sem empresa vinculada; não é possível gerar contas a receber.",
        )
    if empresa_id_request is not None and int(empresa_id_request) != int(eid):
        raise HTTPException(status_code=400, detail="empresa_id não confere com o usuário logado.")
    return int(eid)


def _q2(value: Decimal) -> Decimal:
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _compute_situacao(conta: ContaReceber) -> str:
    """Situação financeira exibida/persistida. Quitada total = Liquidada."""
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


@router.get("", response_model=list[ContaReceberResponse])
def listar_contas_receber(
    documento_numero: Optional[str] = Query(None),
    situacao_financeira: Optional[str] = Query(None),
    cliente_usuario_id: Optional[int] = Query(None),
    campanha_evento_id: Optional[int] = Query(None),
    parcelamento_grupo_id: Optional[str] = Query(None),
    data_vencimento_inicio: Optional[date] = Query(None),
    data_vencimento_fim: Optional[date] = Query(None),
    empresa_id: Optional[int] = Query(
        None,
        description="Obrigatório para master: empresa selecionada no sistema",
    ),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin),
):
    if not _is_master_user(current_user) and getattr(current_user, "empresa_id", None) is None:
        raise HTTPException(
            status_code=400,
            detail="Usuário sem empresa vinculada. Faça logout e login novamente escolhendo a empresa.",
        )
    eid = empresa_id_master_ou_parametro(db, current_user, empresa_id)
    query = _apply_empresa_scope(db.query(ContaReceber), current_user, eid)
    if documento_numero:
        query = query.filter(ContaReceber.documento_numero == documento_numero)
    # situacao_financeira: filtrar após recalcular (coluna no BD pode estar defasada)
    _filtro_situacao = situacao_financeira
    if cliente_usuario_id is not None:
        query = query.filter(ContaReceber.cliente_usuario_id == cliente_usuario_id)
    if campanha_evento_id is not None:
        query = query.filter(ContaReceber.campanha_evento_id == campanha_evento_id)
    if parcelamento_grupo_id:
        query = query.filter(ContaReceber.parcelamento_grupo_id == parcelamento_grupo_id)
    if data_vencimento_inicio:
        query = query.filter(ContaReceber.data_vencimento >= data_vencimento_inicio)
    if data_vencimento_fim:
        query = query.filter(ContaReceber.data_vencimento <= data_vencimento_fim)

    contas = query.order_by(ContaReceber.data_vencimento.asc(), ContaReceber.id.asc()).all()
    for conta in contas:
        # Não usar "x or y" com Decimal: Decimal('0') é falsy e quebraria saldo zerado (Liquidada).
        vo = conta.valor_original
        conta.valor_original = _q2(Decimal(vo if vo is not None else 0))
        ve = conta.valor_encargos
        conta.valor_encargos = _q2(Decimal(ve if ve is not None else 0))
        vd = conta.valor_desconto
        conta.valor_desconto = _q2(Decimal(vd if vd is not None else 0))
        vf = conta.valor_final
        if vf is None:
            vf = vo
        conta.valor_final = _q2(Decimal(vf if vf is not None else 0))
        vab = conta.valor_aberto
        if vab is None:
            conta.valor_aberto = _q2(conta.valor_final)
        else:
            conta.valor_aberto = _q2(Decimal(vab))
        conta.situacao_financeira = _compute_situacao(conta)
    if _filtro_situacao:
        fs = _filtro_situacao.strip().lower()
        if fs in ("liquidada", "pago"):
            contas = [
                c
                for c in contas
                if (c.situacao_financeira or "").strip().lower() in ("liquidada", "pago")
            ]
        else:
            contas = [
                c
                for c in contas
                if (c.situacao_financeira or "").strip().lower() == fs
            ]
    return contas


@router.post("", response_model=list[ContaReceberResponse])
def criar_contas_receber(
    payload: ContaReceberCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin),
):
    empresa_id = _resolve_empresa_id_operacao(db, current_user, payload.empresa_id)

    cliente = db.query(Usuario).filter(Usuario.id == payload.cliente_usuario_id).first()
    if not cliente:
        raise HTTPException(status_code=400, detail="Cliente não encontrado")
    if int(cliente.empresa_id or 0) != empresa_id:
        raise HTTPException(
            status_code=400,
            detail="Cliente pertence a outra empresa; selecione um cliente da sua empresa.",
        )
    if not _usuario_elegivel_cliente_financeiro(cliente):
        raise HTTPException(
            status_code=400,
            detail="Perfil master não pode ser cliente em contas a receber; escolha um usuário da empresa (comum, admin, gerente, etc.).",
        )

    if payload.campanha_evento_id is not None:
        camp = (
            db.query(CampanhaEvento)
            .filter(CampanhaEvento.id == payload.campanha_evento_id)
            .first()
        )
        if not camp:
            raise HTTPException(status_code=400, detail="Campanha/evento não encontrada")
        if int(camp.empresa_id) != empresa_id:
            raise HTTPException(
                status_code=400,
                detail="Campanha/evento pertence a outra empresa.",
            )

    encargos_total = _q2(payload.juros_valor + payload.multa_valor + payload.acrescimo_valor)
    desconto_total = _q2(payload.desconto_valor)
    valor_final_total = _q2(payload.valor_total + encargos_total - desconto_total)
    if valor_final_total <= 0:
        raise HTTPException(status_code=400, detail="Valor final deve ser maior que zero")

    qtd = payload.quantidade_parcelas
    base_original = _q2(payload.valor_total / qtd)
    base_final = _q2(valor_final_total / qtd)
    base_encargos = _q2(encargos_total / qtd)
    base_desconto = _q2(desconto_total / qtd)

    originais = [base_original for _ in range(qtd)]
    finais = [base_final for _ in range(qtd)]
    encargos = [base_encargos for _ in range(qtd)]
    descontos = [base_desconto for _ in range(qtd)]

    originais[-1] = _q2(originais[-1] + (_q2(payload.valor_total) - sum(originais)))
    finais[-1] = _q2(finais[-1] + (valor_final_total - sum(finais)))
    encargos[-1] = _q2(encargos[-1] + (encargos_total - sum(encargos)))
    descontos[-1] = _q2(descontos[-1] + (desconto_total - sum(descontos)))

    grupo_id = uuid4().hex[:12].upper()
    base_doc = f"DOC-{date.today().strftime('%Y%m%d')}"
    ultimo = (
        db.query(ContaReceber)
        .filter(ContaReceber.empresa_id == empresa_id, ContaReceber.documento_numero.like(f"{base_doc}%"))
        .count()
    )
    documento_numero = f"{base_doc}-{ultimo + 1:04d}"

    criadas = []
    for idx in range(qtd):
        conta = ContaReceber(
            empresa_id=empresa_id,
            cliente_usuario_id=payload.cliente_usuario_id,
            campanha_evento_id=payload.campanha_evento_id,
            documento_numero=documento_numero,
            parcelamento_grupo_id=grupo_id,
            parcela_numero=idx + 1,
            total_parcelas=qtd,
            data_emissao=payload.data_emissao,
            data_vencimento=payload.primeiro_vencimento + timedelta(days=30 * idx),
            valor_original=originais[idx],
            valor_encargos=encargos[idx],
            valor_desconto=descontos[idx],
            valor_final=finais[idx],
            valor_aberto=finais[idx],
            status_operacional="ativo",
            situacao_financeira="pendente",
            observacao=payload.observacao,
        )
        db.add(conta)
        criadas.append(conta)
    db.commit()
    for conta in criadas:
        db.refresh(conta)
    return criadas


@router.post("/{conta_id}/recebimentos", response_model=ContaReceberResponse)
def registrar_recebimento(
    conta_id: int,
    payload: RecebimentoCreate,
    empresa_id: Optional[int] = Query(
        None,
        description="Obrigatório para master: empresa selecionada no sistema",
    ),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin),
):
    eid = empresa_id_master_ou_parametro(db, current_user, empresa_id)
    conta = _apply_empresa_scope(db.query(ContaReceber), current_user, eid).filter(
        ContaReceber.id == conta_id
    ).first()
    if not conta:
        raise HTTPException(status_code=404, detail="Conta não encontrada")
    if conta.status_operacional != "ativo":
        raise HTTPException(status_code=400, detail="Conta não está ativa para recebimento")
    aberto = _q2(Decimal(conta.valor_aberto or 0))
    if aberto <= 0:
        raise HTTPException(
            status_code=400,
            detail="Esta parcela já está quitada (sem saldo em aberto). Atualize a lista antes de receber novamente.",
        )

    valor_recebido = _q2(payload.valor_recebido)
    if valor_recebido > aberto:
        raise HTTPException(
            status_code=400,
            detail=f"Valor recebido ({valor_recebido}) é maior que o saldo em aberto ({aberto}).",
        )

    rec = RecebimentoContaReceber(
        conta_receber_id=conta.id,
        forma_pagamento_id=payload.forma_pagamento_id,
        data_recebimento=payload.data_recebimento,
        valor_recebido=valor_recebido,
        observacao=payload.observacao,
        criado_por=current_user.id,
    )
    db.add(rec)
    novo_aberto = _q2(aberto - valor_recebido)
    if novo_aberto < Decimal("0.00"):
        novo_aberto = Decimal("0.00")
    conta.valor_aberto = novo_aberto
    conta.situacao_financeira = _compute_situacao(conta)
    db.commit()
    db.refresh(conta)
    return conta


@router.post("/grupo/{parcelamento_grupo_id}/simular-renegociacao", response_model=RenegociacaoPreviewResponse)
def simular_renegociacao_grupo(
    parcelamento_grupo_id: str,
    payload: RenegociacaoCreate,
    empresa_id: Optional[int] = Query(
        None,
        description="Obrigatório para master: empresa selecionada no sistema",
    ),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin),
):
    eid = empresa_id_master_ou_parametro(db, current_user, empresa_id)
    contas_ativas = (
        _apply_empresa_scope(db.query(ContaReceber), current_user, eid)
        .filter(
            ContaReceber.parcelamento_grupo_id == parcelamento_grupo_id,
            ContaReceber.status_operacional == "ativo",
        )
        .order_by(ContaReceber.parcela_numero.asc())
        .all()
    )
    if not contas_ativas:
        raise HTTPException(status_code=404, detail="Grupo de parcelamento ativo não encontrado")

    saldo_total = _q2(sum(Decimal(c.valor_aberto or 0) for c in contas_ativas))
    if saldo_total <= 0:
        raise HTTPException(status_code=400, detail="Grupo sem saldo para renegociação")

    encargos_total = _q2(payload.juros_valor + payload.multa_valor + payload.acrescimo_valor)
    desconto_total = _q2(payload.desconto_valor)
    valor_final_total = _q2(saldo_total + encargos_total - desconto_total)
    if valor_final_total <= 0:
        raise HTTPException(status_code=400, detail="Valor final inválido para renegociação")

    qtd = payload.quantidade_parcelas
    base_original = _q2(saldo_total / qtd)
    base_final = _q2(valor_final_total / qtd)
    base_encargos = _q2(encargos_total / qtd)
    base_desconto = _q2(desconto_total / qtd)

    parcelas_original = [base_original for _ in range(qtd)]
    parcelas_final = [base_final for _ in range(qtd)]
    parcelas_encargos = [base_encargos for _ in range(qtd)]
    parcelas_desconto = [base_desconto for _ in range(qtd)]

    parcelas_original[-1] = _q2(parcelas_original[-1] + (saldo_total - sum(parcelas_original)))
    parcelas_final[-1] = _q2(parcelas_final[-1] + (valor_final_total - sum(parcelas_final)))
    parcelas_encargos[-1] = _q2(parcelas_encargos[-1] + (encargos_total - sum(parcelas_encargos)))
    parcelas_desconto[-1] = _q2(parcelas_desconto[-1] + (desconto_total - sum(parcelas_desconto)))

    parcelas = []
    for idx in range(qtd):
        parcelas.append(
            {
                "parcela_numero": idx + 1,
                "total_parcelas": qtd,
                "data_vencimento": payload.novo_primeiro_vencimento + timedelta(days=30 * idx),
                "valor_original": parcelas_original[idx],
                "valor_encargos": parcelas_encargos[idx],
                "valor_desconto": parcelas_desconto[idx],
                "valor_final": parcelas_final[idx],
            }
        )
    return {"saldo_total": saldo_total, "valor_final_total": valor_final_total, "parcelas": parcelas}


@router.post("/grupo/{parcelamento_grupo_id}/renegociar", response_model=list[ContaReceberResponse])
def renegociar_grupo(
    parcelamento_grupo_id: str,
    payload: RenegociacaoCreate,
    empresa_id: Optional[int] = Query(
        None,
        description="Obrigatório para master: empresa selecionada no sistema",
    ),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin),
):
    eid = empresa_id_master_ou_parametro(db, current_user, empresa_id)
    contas_ativas = (
        _apply_empresa_scope(db.query(ContaReceber), current_user, eid)
        .filter(
            ContaReceber.parcelamento_grupo_id == parcelamento_grupo_id,
            ContaReceber.status_operacional == "ativo",
        )
        .order_by(ContaReceber.parcela_numero.asc())
        .all()
    )
    if not contas_ativas:
        raise HTTPException(status_code=404, detail="Grupo de parcelamento ativo não encontrado")

    empresa_conta = int(contas_ativas[0].empresa_id)
    cliente_usuario_id = contas_ativas[0].cliente_usuario_id
    campanha_evento_id = contas_ativas[0].campanha_evento_id
    valor_saldo = _q2(sum(Decimal(c.valor_aberto or 0) for c in contas_ativas))
    if valor_saldo <= 0:
        raise HTTPException(status_code=400, detail="Grupo sem saldo para renegociação")

    for conta in contas_ativas:
        conta.status_operacional = "renegociado"

    novo_documento = f"DOC-REN-{date.today().strftime('%Y%m%d')}-{uuid4().hex[:6].upper()}"
    qtd = payload.quantidade_parcelas
    encargos_total = _q2(payload.juros_valor + payload.multa_valor + payload.acrescimo_valor)
    desconto_total = _q2(payload.desconto_valor)
    valor_final_total = _q2(valor_saldo + encargos_total - desconto_total)
    if valor_final_total <= 0:
        raise HTTPException(status_code=400, detail="Valor final inválido para renegociação")

    base_original = _q2(valor_saldo / qtd)
    base_final = _q2(valor_final_total / qtd)
    base_encargos = _q2(encargos_total / qtd)
    base_desconto = _q2(desconto_total / qtd)

    parcelas_original = [base_original for _ in range(qtd)]
    parcelas_final = [base_final for _ in range(qtd)]
    parcelas_encargos = [base_encargos for _ in range(qtd)]
    parcelas_desconto = [base_desconto for _ in range(qtd)]

    parcelas_original[-1] = _q2(parcelas_original[-1] + (valor_saldo - sum(parcelas_original)))
    parcelas_final[-1] = _q2(parcelas_final[-1] + (valor_final_total - sum(parcelas_final)))
    parcelas_encargos[-1] = _q2(parcelas_encargos[-1] + (encargos_total - sum(parcelas_encargos)))
    parcelas_desconto[-1] = _q2(parcelas_desconto[-1] + (desconto_total - sum(parcelas_desconto)))

    novo_grupo = uuid4().hex[:12].upper()
    novas = []
    for idx in range(qtd):
        nova = ContaReceber(
            empresa_id=empresa_conta,
            cliente_usuario_id=cliente_usuario_id,
            campanha_evento_id=campanha_evento_id,
            documento_numero=novo_documento,
            parcelamento_grupo_id=novo_grupo,
            parcela_numero=idx + 1,
            total_parcelas=qtd,
            data_emissao=date.today(),
            data_vencimento=payload.novo_primeiro_vencimento + timedelta(days=30 * idx),
            valor_original=parcelas_original[idx],
            valor_encargos=parcelas_encargos[idx],
            valor_desconto=parcelas_desconto[idx],
            valor_final=parcelas_final[idx],
            valor_aberto=parcelas_final[idx],
            status_operacional="ativo",
            situacao_financeira="pendente",
            observacao=payload.observacao,
        )
        db.add(nova)
        novas.append(nova)
    db.commit()
    for nova in novas:
        db.refresh(nova)
    return novas
