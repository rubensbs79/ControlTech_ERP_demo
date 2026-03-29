from datetime import timedelta
from sqlalchemy import or_
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.config import settings
from app.models.usuario import Usuario
from app.models.sindicato import Sindicato
from app.schemas.auth import LoginRequest, Token
from typing import List, Optional


def authenticate_user(db: Session, login_data: LoginRequest, empresa_id: Optional[int] = None) -> Usuario:
    """Autentica usuário e retorna o usuário se válido"""
    # Buscar todos os usuários com aquele email
    users = db.query(Usuario).filter(Usuario.email == login_data.email).all()
    
    if not users:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos"
        )
    
    # Verificar senha com o primeiro usuário (todos devem ter a mesma senha)
    first_user = users[0]
    if not verify_password(login_data.senha, first_user.senha_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos"
        )
    
    # Se empresa_id foi especificado, buscar o usuário específico
    if empresa_id is not None:
        user = next((u for u in users if u.empresa_id == empresa_id), None)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuário não encontrado para esta empresa"
            )
    else:
        # Se não especificou empresa e há apenas um usuário, usar esse
        if len(users) == 1:
            user = users[0]
        else:
            # Múltiplos usuários - retornar o primeiro (a chamada deve ser feita com empresa_id)
            user = users[0]
    
    if not user.ativo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuário inativo"
        )
    
    # Verificar pendência de aprovação (pode ser None para usuários antigos)
    # Se None ou False, permite login; apenas True bloqueia
    # Usar getattr com default=False para evitar erros se campo não existir
    pendente = getattr(user, 'pendente_aprovacao', False)
    if pendente is True:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cadastro pendente de aprovação do administrador"
        )
    
    return user


def get_user_empresas(db: Session, email: str) -> List[Sindicato]:
    """Retorna lista de empresas disponíveis para um email"""
    # NULL em pendente_aprovacao = não pendente (mesma regra do login com getattr)
    usuarios = db.query(Usuario).filter(
        Usuario.email == email,
        Usuario.ativo == True,
        or_(Usuario.pendente_aprovacao == False, Usuario.pendente_aprovacao.is_(None)),
    ).all()
    
    empresa_ids = [u.empresa_id for u in usuarios if u.empresa_id is not None]
    if not empresa_ids:
        return []
    
    empresas = db.query(Sindicato).filter(Sindicato.id.in_(empresa_ids)).all()
    return empresas


def create_token_for_user(user: Usuario) -> Token:
    """Cria token JWT para o usuário"""
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token_data = {
        "sub": user.email,
        "user_id": user.id,
        "tipo_usuario": user.tipo_usuario_str
    }
    # Incluir empresa_id no token se existir
    if user.empresa_id:
        token_data["empresa_id"] = user.empresa_id
    
    access_token = create_access_token(
        data=token_data,
        expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")

