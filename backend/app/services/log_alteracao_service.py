import json
from sqlalchemy.orm import Session
from app.models.log_alteracao import LogAlteracao


def criar_log_alteracao_contribuicao(
    db: Session,
    contribuicao_id: int,
    campo_alterado: str,
    valor_anterior: any,
    valor_novo: any,
    valor_anterior_label: str = None,
    valor_novo_label: str = None,
    alterado_por: int = None,
    motivo: str = None
) -> LogAlteracao:
    """
    Cria log de alteração de uma contribuição
    
    Args:
        db: Sessão do banco de dados
        contribuicao_id: ID da contribuição alterada
        campo_alterado: Nome do campo alterado (ex: 'categoria_id', 'campanha_evento_id')
        valor_anterior: Valor anterior (pode ser ID, string, etc)
        valor_novo: Valor novo (pode ser ID, string, etc)
        valor_anterior_label: Label amigável do valor anterior (ex: nome da categoria)
        valor_novo_label: Label amigável do valor novo (ex: nome da categoria)
        alterado_por: ID do usuário que fez a alteração
        motivo: Motivo da alteração (opcional)
    """
    # Converter valores para string se necessário
    valor_ant_str = str(valor_anterior) if valor_anterior is not None else None
    valor_nov_str = str(valor_novo) if valor_novo is not None else None
    
    log = LogAlteracao(
        tipo_registro="contribuicao",
        registro_id=contribuicao_id,
        alterado_por=alterado_por,
        campo_alterado=campo_alterado,
        valor_anterior=valor_ant_str,
        valor_novo=valor_nov_str,
        valor_anterior_label=valor_anterior_label,
        valor_novo_label=valor_novo_label,
        motivo=motivo
    )
    
    db.add(log)
    db.flush()  # Para obter o ID do log se necessário
    return log





