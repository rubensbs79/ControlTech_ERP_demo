import json
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from decimal import Decimal
from app.models.log_exclusao import LogExclusao
from app.models.contribuicao import Contribuicao, StatusContribuicao
from app.models.despesa import Despesa
from app.models.categoria_contribuicao import CategoriaContribuicao
from app.models.tipo_despesa import TipoDespesa


def restaurar_contribuicao(
    db: Session,
    log: LogExclusao,
    restaurado_por: int
) -> Contribuicao:
    """Restaura uma contribuição a partir do log de exclusão"""
    if log.tipo_registro != "contribuicao":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Log não é de uma contribuição"
        )
    
    if log.restaurado:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registro já foi restaurado anteriormente"
        )
    
    # Parse dos dados do log
    dados = json.loads(log.dados_registro)
    
    # Verificar se categoria ainda existe e está ativa
    categoria = db.query(CategoriaContribuicao).filter(
        CategoriaContribuicao.id == dados["categoria_id"],
        CategoriaContribuicao.ativo == True
    ).first()
    
    if not categoria:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Categoria '{dados.get('categoria_nome', 'N/A')}' não existe mais ou está inativa. Não é possível restaurar."
        )
    
    # Verificar se usuário ainda existe
    from app.models.usuario import Usuario
    usuario = db.query(Usuario).filter(Usuario.id == dados["usuario_id"]).first()
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Usuário '{dados.get('usuario_nome', 'N/A')}' não existe mais. Não é possível restaurar."
        )
    
    # Criar nova contribuição com os dados do log
    contribuicao = Contribuicao(
        usuario_id=dados["usuario_id"],
        categoria_id=dados["categoria_id"],
        valor=Decimal(str(dados["valor"])),
        data_pagamento=datetime.fromisoformat(dados["data_pagamento"]).date() if dados.get("data_pagamento") else None,
        comprovante_path=dados.get("comprovante_path"),
        comprovante_nome=dados.get("comprovante_nome"),
        status=dados.get("status", StatusContribuicao.PENDENTE.value),
        observacoes=dados.get("observacoes"),
        conciliado_por=dados.get("conciliado_por"),
        data_conciliacao=datetime.fromisoformat(dados["data_conciliacao"]) if dados.get("data_conciliacao") else None,
    )
    
    db.add(contribuicao)
    db.flush()
    
    # Marcar log como restaurado
    log.restaurado = True
    log.restaurado_por = restaurado_por
    log.data_restauracao = datetime.utcnow()
    
    db.flush()
    
    return contribuicao


def restaurar_despesa(
    db: Session,
    log: LogExclusao,
    restaurado_por: int
) -> Despesa:
    """Restaura uma despesa a partir do log de exclusão"""
    if log.tipo_registro != "despesa":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Log não é de uma despesa"
        )
    
    if log.restaurado:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registro já foi restaurado anteriormente"
        )
    
    # Parse dos dados do log
    dados = json.loads(log.dados_registro)
    
    # Verificar se tipo ainda existe e está ativo
    tipo = db.query(TipoDespesa).filter(
        TipoDespesa.id == dados["tipo_id"],
        TipoDespesa.ativo == True
    ).first()
    
    if not tipo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tipo de despesa '{dados.get('tipo_nome', 'N/A')}' não existe mais ou está inativo. Não é possível restaurar."
        )
    
    # Criar nova despesa com os dados do log
    despesa = Despesa(
        tipo_id=dados["tipo_id"],
        valor=Decimal(str(dados["valor"])),
        data_pagamento=datetime.fromisoformat(dados["data_pagamento"]).date() if dados.get("data_pagamento") else None,
        descricao=dados.get("descricao"),
        comprovante_path=dados.get("comprovante_path"),
        comprovante_nome=dados.get("comprovante_nome"),
        lancado_por=dados.get("lancado_por"),
    )
    
    db.add(despesa)
    db.flush()
    
    # Marcar log como restaurado
    log.restaurado = True
    log.restaurado_por = restaurado_por
    log.data_restauracao = datetime.utcnow()
    
    db.flush()
    
    return despesa






