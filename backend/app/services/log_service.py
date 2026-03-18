import json
from sqlalchemy.orm import Session
from datetime import date
from decimal import Decimal
from app.models.log_exclusao import LogExclusao
from app.models.contribuicao import Contribuicao
from app.models.despesa import Despesa
from app.models.usuario import Usuario


def criar_log_exclusao_contribuicao(
    db: Session,
    contribuicao: Contribuicao,
    excluido_por: int,
    motivo: str = None
) -> LogExclusao:
    """Cria log de exclusão de uma contribuição"""
    # Serializar dados da contribuição
    dados_json = {
        "usuario_id": contribuicao.usuario_id,
        "usuario_nome": contribuicao.usuario.nome if contribuicao.usuario else None,
        "categoria_id": contribuicao.categoria_id,
        "categoria_nome": contribuicao.categoria.nome if contribuicao.categoria else None,
        "valor": float(contribuicao.valor),
        "data_pagamento": contribuicao.data_pagamento.isoformat() if contribuicao.data_pagamento else None,
        "status": contribuicao.status,
        "observacoes": contribuicao.observacoes,
        "comprovante_path": contribuicao.comprovante_path,
        "comprovante_nome": contribuicao.comprovante_nome,
        "conciliado_por": contribuicao.conciliado_por,
        "data_conciliacao": contribuicao.data_conciliacao.isoformat() if contribuicao.data_conciliacao else None,
        "created_at": contribuicao.created_at.isoformat() if contribuicao.created_at else None,
    }
    
    log = LogExclusao(
        tipo_registro="contribuicao",
        registro_id=contribuicao.id,
        excluido_por=excluido_por,
        dados_registro=json.dumps(dados_json, ensure_ascii=False),
        valor=contribuicao.valor,
        data_registro=contribuicao.data_pagamento,
        motivo=motivo
    )
    
    db.add(log)
    db.flush()  # Para obter o ID do log se necessário
    return log


def criar_log_exclusao_despesa(
    db: Session,
    despesa: Despesa,
    excluido_por: int,
    motivo: str = None
) -> LogExclusao:
    """Cria log de exclusão de uma despesa"""
    # Serializar dados da despesa
    dados_json = {
        "tipo_id": despesa.tipo_id,
        "tipo_nome": despesa.tipo.nome if despesa.tipo else None,
        "valor": float(despesa.valor),
        "data_pagamento": despesa.data_pagamento.isoformat() if despesa.data_pagamento else None,
        "descricao": despesa.descricao,
        "comprovante_path": despesa.comprovante_path,
        "comprovante_nome": despesa.comprovante_nome,
        "lancado_por": despesa.lancado_por,
        "lancador_nome": despesa.lancador.nome if despesa.lancador else None,
        "created_at": despesa.created_at.isoformat() if despesa.created_at else None,
    }
    
    log = LogExclusao(
        tipo_registro="despesa",
        registro_id=despesa.id,
        excluido_por=excluido_por,
        dados_registro=json.dumps(dados_json, ensure_ascii=False),
        valor=despesa.valor,
        data_registro=despesa.data_pagamento,
        motivo=motivo
    )
    
    db.add(log)
    db.flush()  # Para obter o ID do log se necessário
    return log


def criar_log_exclusao_usuario(
    db: Session,
    usuario: Usuario,
    excluido_por: int,
    motivo: str = None
) -> LogExclusao:
    """Cria log de exclusão de um usuário"""
    # Serializar dados do usuário
    # Acessar relacionamentos de forma segura
    classe_nome = None
    try:
        if hasattr(usuario, 'classe') and usuario.classe:
            classe_nome = usuario.classe.nome
    except Exception:
        pass
    
    empresa_nome = None
    try:
        if hasattr(usuario, 'empresa') and usuario.empresa:
            empresa_nome = getattr(usuario.empresa, 'nome_fantasia', None) or getattr(usuario.empresa, 'razao_social', None)
    except Exception:
        pass
    
    dados_json = {
        "id": usuario.id,
        "nome": usuario.nome,
        "cpf": usuario.cpf,
        "email": usuario.email,
        "telefone": usuario.telefone,
        "endereco": usuario.endereco,
        "data_nascimento": usuario.data_nascimento.isoformat() if usuario.data_nascimento else None,
        "tipo_usuario": usuario.tipo_usuario,
        "ativo": usuario.ativo,
        "pendente_aprovacao": usuario.pendente_aprovacao,
        "classe_id": usuario.classe_id,
        "classe_nome": classe_nome,
        "empresa_id": usuario.empresa_id,
        "empresa_nome": empresa_nome,
        "is_master": usuario.is_master,
        "created_at": usuario.created_at.isoformat() if usuario.created_at else None,
        "updated_at": usuario.updated_at.isoformat() if usuario.updated_at else None,
    }
    
    log = LogExclusao(
        tipo_registro="usuario",
        registro_id=usuario.id,
        excluido_por=excluido_por,
        dados_registro=json.dumps(dados_json, ensure_ascii=False),
        valor=None,  # Usuário não tem valor monetário
        data_registro=usuario.created_at.date() if usuario.created_at else None,
        motivo=motivo
    )
    
    db.add(log)
    db.flush()  # Para obter o ID do log se necessário
    return log
