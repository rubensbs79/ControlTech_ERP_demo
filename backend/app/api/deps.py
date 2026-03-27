from typing import Optional, List
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.usuario import Usuario

security = HTTPBearer()


def _pick_usuario_por_email(
    db: Session,
    email: str,
    empresa_id_token: Optional[int],
) -> Optional[Usuario]:
    """
    Resolve o registro de usuário para o JWT.

    Com empresa_id no token: linha exata (email + empresa).
    Sem empresa_id: se houver vários usuários com o mesmo email, não usar .first() (ordem indefinida):
    prioriza is_master / tipo master — senão o menor id (determinístico).
    """
    if empresa_id_token is not None:
        return (
            db.query(Usuario)
            .filter(
                Usuario.email == email,
                Usuario.empresa_id == int(empresa_id_token),
            )
            .first()
        )

    users: List[Usuario] = (
        db.query(Usuario).filter(Usuario.email == email).order_by(Usuario.id.asc()).all()
    )
    if not users:
        return None
    if len(users) == 1:
        return users[0]

    for u in users:
        if getattr(u, "is_master", False):
            return u
    for u in users:
        t = (u.tipo_usuario_str or "").lower().strip() if hasattr(u, "tipo_usuario_str") else ""
        if t == "master":
            return u
    return users[0]


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Usuario:
    """Obtém o usuário atual autenticado"""
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    email: str = payload.get("sub")
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Identidade canônica: user_id no JWT (create_token_for_user) evita linha errada com mesmo email.
    user_id_payload = payload.get("user_id")
    if user_id_payload is not None:
        uid = int(user_id_payload)
        u = db.query(Usuario).filter(Usuario.id == uid).first()
        em = (email or "").strip().lower()
        uem = (u.email or "").strip().lower() if u else ""
        if u is None or uem != em:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido para este usuário",
                headers={"WWW-Authenticate": "Bearer"},
            )
        user = u
    else:
        # Tokens antigos sem user_id: empresa_id no token ou priorizar master se houver duplicata de email
        empresa_id_token = payload.get("empresa_id")
        if empresa_id_token is not None:
            empresa_id_token = int(empresa_id_token)
        user = _pick_usuario_por_email(db, email, empresa_id_token)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário não encontrado",
        )
    
    if not user.ativo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuário inativo",
        )
    
    # Verificar pendência de aprovação
    pendente = getattr(user, 'pendente_aprovacao', False)
    if pendente is True:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cadastro pendente de aprovação do administrador",
        )
    
    return user


def get_current_active_admin(
    current_user: Usuario = Depends(get_current_user)
) -> Usuario:
    """Verifica se o usuário atual é admin ou master"""
    tipo = (current_user.tipo_usuario_str or "").lower().strip()
    is_master = getattr(current_user, 'is_master', False)
    
    if tipo not in ["admin", "master"] and not is_master:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado. Apenas administradores podem acessar este recurso.",
        )
    return current_user


def get_current_master_user(
    current_user: Usuario = Depends(get_current_user)
) -> Usuario:
    """Verifica se o usuário atual é master (acesso a todas empresas)"""
    tipo = (current_user.tipo_usuario_str or "").lower().strip()
    is_master = getattr(current_user, 'is_master', False)
    
    if tipo != "master" and not is_master:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado. Apenas usuários master podem acessar este recurso.",
        )
    return current_user


def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False)),
    db: Session = Depends(get_db)
) -> Optional[Usuario]:
    """Obtém o usuário atual se autenticado, retorna None se não autenticado"""
    if not credentials:
        return None
    
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if payload is None:
        return None
    
    email: str = payload.get("sub")
    if email is None:
        return None
    
    user_id_payload = payload.get("user_id")
    if user_id_payload is not None:
        uid = int(user_id_payload)
        u = db.query(Usuario).filter(Usuario.id == uid).first()
        em = (email or "").strip().lower()
        uem = (u.email or "").strip().lower() if u else ""
        if u is None or uem != em:
            return None
        user = u
    else:
        empresa_id_token = payload.get("empresa_id")
        if empresa_id_token is not None:
            empresa_id_token = int(empresa_id_token)
        user = _pick_usuario_por_email(db, email, empresa_id_token)

    if user is None or not user.ativo:
        return None
    
    # Verificar pendência de aprovação
    pendente = getattr(user, 'pendente_aprovacao', False)
    if pendente is True:
        return None
    
    return user

