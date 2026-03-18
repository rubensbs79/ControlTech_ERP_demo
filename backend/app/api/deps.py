from typing import Optional, Generator
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.usuario import Usuario, TipoUsuario
from app.schemas.auth import TokenData

security = HTTPBearer()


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
    
    # Se o token contém empresa_id, buscar usuário específico dessa empresa
    # Isso é necessário quando um usuário tem acesso a múltiplas empresas
    empresa_id_token = payload.get("empresa_id")
    if empresa_id_token is not None:
        user = db.query(Usuario).filter(
            Usuario.email == email,
            Usuario.empresa_id == int(empresa_id_token)
        ).first()
    else:
        # Se não tem empresa_id no token, buscar qualquer usuário com aquele email (compatibilidade)
        user = db.query(Usuario).filter(Usuario.email == email).first()
    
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
    tipo = current_user.tipo_usuario_str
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
    tipo = current_user.tipo_usuario_str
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
    
    # Se o token contém empresa_id, buscar usuário específico dessa empresa
    empresa_id_token = payload.get("empresa_id")
    if empresa_id_token is not None:
        user = db.query(Usuario).filter(
            Usuario.email == email,
            Usuario.empresa_id == int(empresa_id_token)
        ).first()
    else:
        # Se não tem empresa_id no token, buscar qualquer usuário com aquele email (compatibilidade)
        user = db.query(Usuario).filter(Usuario.email == email).first()
    
    if user is None or not user.ativo:
        return None
    
    # Verificar pendência de aprovação
    pendente = getattr(user, 'pendente_aprovacao', False)
    if pendente is True:
        return None
    
    return user

