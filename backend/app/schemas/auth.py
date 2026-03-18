from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, Union
from datetime import date


class LoginRequest(BaseModel):
    email: EmailStr
    senha: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RecuperarSenhaRequest(BaseModel):
    email: EmailStr


class RedefinirSenhaRequest(BaseModel):
    token: str
    nova_senha: str = Field(..., min_length=8)


class CadastroPublicoRequest(BaseModel):
    nome: str = Field(..., min_length=3, max_length=255)
    cpf: str = Field(..., min_length=11, max_length=14)
    email: EmailStr
    telefone: str = Field(..., min_length=10, max_length=20)
    endereco: str = Field(..., min_length=5)
    data_nascimento: Union[date, str] = Field(..., description="Data de nascimento (obrigatória)")
    senha: str = Field(..., min_length=8)
    empresa_id: int = Field(..., description="ID da empresa para solicitar acesso")
    classe_id: Optional[int] = None
    
    @validator('data_nascimento', pre=True)
    def validate_data_nascimento(cls, v):
        if v is None or v == '' or (isinstance(v, str) and v.strip() == ''):
            raise ValueError('Data de nascimento é obrigatória')
        if isinstance(v, str):
            try:
                return date.fromisoformat(v)
            except (ValueError, TypeError):
                raise ValueError('Data de nascimento inválida. Use o formato YYYY-MM-DD')
        return v


class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[int] = None
    tipo_usuario: Optional[str] = None


class EmpresaSelecao(BaseModel):
    id: int
    nome_fantasia: str
    razao_social: str


class LoginResponse(BaseModel):
    requires_empresa_selection: bool = False
    empresas: Optional[list[EmpresaSelecao]] = None
    token: Optional[Token] = None


class LoginComEmpresaRequest(BaseModel):
    email: EmailStr
    senha: str
    empresa_id: int
