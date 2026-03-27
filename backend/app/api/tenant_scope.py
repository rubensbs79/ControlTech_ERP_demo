"""Resolução de tenant para usuário master (instalação com uma empresa só)."""
from typing import Optional

from sqlalchemy.orm import Session

from app.models.sindicato import Sindicato
from app.models.usuario import Usuario


def is_master_user(user: Usuario) -> bool:
    if getattr(user, "is_master", False):
        return True
    t = (getattr(user, "tipo_usuario_str", None) or "").lower().strip()
    return t == "master"


def empresa_id_master_ou_parametro(
    db: Session,
    current_user: Usuario,
    empresa_id_param: Optional[int],
) -> Optional[int]:
    """
    Master com empresa_id na query: usa esse id.
    Master sem parâmetro e com exatamente 1 empresa cadastrada: usa essa (demo / tenant único).
    Demais perfis: retorna empresa_id_param sem alteração (escopo vem do usuário em outros pontos).
    """
    if not is_master_user(current_user):
        return empresa_id_param
    if empresa_id_param is not None:
        return int(empresa_id_param)
    n = db.query(Sindicato).count()
    if n == 1:
        row = db.query(Sindicato).order_by(Sindicato.id.asc()).first()
        return int(row.id) if row else None
    return None
