from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime, date
from app.models.usuario import TipoUsuario


class UsuarioBase(BaseModel):
    nome: str = Field(..., min_length=3, max_length=255)
    cpf: str = Field(..., min_length=11, max_length=18)  # Aceita CPF (11) ou CNPJ (14)
    email: EmailStr
    telefone: str = Field(..., min_length=10, max_length=20)
    endereco: str = Field(..., min_length=5)
    data_nascimento: Optional[date] = None
    # Removido validator de CPF do UsuarioBase - será validado apenas em Create/Update
    
    @validator('data_nascimento', pre=True)
    def validate_data_nascimento(cls, v):
        if v is None or v == '' or (isinstance(v, str) and v.strip() == ''):
            return None
        if isinstance(v, str):
            try:
                return date.fromisoformat(v)
            except (ValueError, TypeError):
                return None
        return v


class UsuarioCreate(UsuarioBase):
    senha: str = Field(..., min_length=8)
    tipo_usuario: Optional[TipoUsuario] = TipoUsuario.COMUM
    classe_id: Optional[int] = None
    data_nascimento: Optional[date] = None
    
    @validator('cpf')
    def validate_cpf_cnpj(cls, v):
        # Validar CPF ou CNPJ apenas na criação
        from app.utils.validators import validar_cpf_cnpj
        import re
        cpf_numeros = re.sub(r'\D', '', v)
        valido, tipo = validar_cpf_cnpj(cpf_numeros)
        if not valido:
            raise ValueError('CPF/CNPJ inválido. Verifique os dígitos verificadores.')
        return cpf_numeros


class UsuarioUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=3, max_length=255)
    cpf: Optional[str] = Field(None, min_length=11, max_length=18)
    email: Optional[EmailStr] = None
    telefone: Optional[str] = Field(None, min_length=10, max_length=20)
    endereco: Optional[str] = Field(None, min_length=5)
    data_nascimento: Optional[date] = None
    ativo: Optional[bool] = None
    tipo_usuario: Optional[TipoUsuario] = None
    classe_id: Optional[int] = None
    
    @validator('cpf', pre=True)
    def normalize_cpf(cls, v):
        # Apenas normalizar o CPF (remover formatação), sem validar dígitos verificadores
        # A validação de dígitos verificadores será feita no endpoint apenas se o CPF mudou
        if v is None:
            return v
        import re
        cpf_numeros = re.sub(r'\D', '', v)
        return cpf_numeros


class UsuarioSenhaUpdate(BaseModel):
    senha_atual: str
    senha_nova: str = Field(..., min_length=8)


class ClasseInfo(BaseModel):
    """Informações básicas da classe"""
    id: int
    nome: str

    class Config:
        from_attributes = True


class EmpresaInfo(BaseModel):
    """Informações básicas da empresa"""
    id: int
    nome_fantasia: str
    razao_social: str

    class Config:
        from_attributes = True


class UsuarioResponse(UsuarioBase):
    id: int
    tipo_usuario: str
    is_master: Optional[bool] = False
    ativo: bool
    classe_id: Optional[int] = None
    classe: Optional[ClasseInfo] = None
    empresa_id: Optional[int] = None
    empresa: Optional[EmpresaInfo] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

    @classmethod
    def from_orm(cls, obj):
        """Converte modelo para schema, garantindo tipo_usuario como string"""
        classe_info = None
        if hasattr(obj, 'classe') and obj.classe:
            try:
                classe_info = ClasseInfo(id=obj.classe.id, nome=obj.classe.nome)
            except Exception:
                pass
        
        empresa_info = None
        if hasattr(obj, 'empresa') and obj.empresa:
            try:
                empresa_info = EmpresaInfo(
                    id=obj.empresa.id,
                    nome_fantasia=obj.empresa.nome_fantasia,
                    razao_social=obj.empresa.razao_social
                )
            except Exception:
                pass
        
        data_nasc = getattr(obj, 'data_nascimento', None)

        # Usar model_construct para pular validação, já que estamos lendo dados existentes
        # que podem ter valores legados (como CPFs inválidos ou zeros)
        try:
            # Pydantic v2 - model_construct pula validação
            return cls.model_construct(
                id=obj.id,
                nome=obj.nome,
                cpf=obj.cpf,  # Aceitar como está, sem validação
                email=obj.email,
                telefone=obj.telefone,
                endereco=obj.endereco,
                data_nascimento=data_nasc,
                tipo_usuario=obj.tipo_usuario_str if hasattr(obj, 'tipo_usuario_str') else (obj.tipo_usuario if isinstance(obj.tipo_usuario, str) else obj.tipo_usuario.value),
                is_master=bool(getattr(obj, 'is_master', False)),
                ativo=obj.ativo,
                classe_id=getattr(obj, 'classe_id', None),
                classe=classe_info,
                empresa_id=getattr(obj, 'empresa_id', None),
                empresa=empresa_info,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except (AttributeError, TypeError) as e:
            # Fallback: tentar criar normalmente (se model_construct não existir)
            # Como removemos o validator do UsuarioBase, não deve validar CPF
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"model_construct não disponível, usando método normal: {e}")
            data = {
                "id": obj.id,
                "nome": obj.nome,
                "cpf": obj.cpf,
                "email": obj.email,
                "telefone": obj.telefone,
                "endereco": obj.endereco,
                "data_nascimento": getattr(obj, 'data_nascimento', None),
                "tipo_usuario": obj.tipo_usuario_str if hasattr(obj, 'tipo_usuario_str') else (obj.tipo_usuario if isinstance(obj.tipo_usuario, str) else obj.tipo_usuario.value),
                "is_master": bool(getattr(obj, 'is_master', False)),
                "ativo": obj.ativo,
                "classe_id": getattr(obj, 'classe_id', None),
                "classe": classe_info,
                "empresa_id": getattr(obj, 'empresa_id', None),
                "empresa": empresa_info,
                "created_at": obj.created_at,
                "updated_at": obj.updated_at,
            }
            return cls(**data)

