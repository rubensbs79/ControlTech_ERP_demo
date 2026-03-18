from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
from decimal import Decimal


class EmpresaBase(BaseModel):
    razao_social: str = Field(..., min_length=3, max_length=255)
    nome_fantasia: str = Field(..., min_length=3, max_length=255)
    cnpj: str = Field(..., min_length=14, max_length=18)
    endereco: str = Field(..., min_length=5)
    email: EmailStr
    telefone: str = Field(..., min_length=10, max_length=20)

    @validator('cnpj')
    def validate_cnpj(cls, v):
        # Remove caracteres não numéricos
        cnpj_numeros = ''.join(filter(str.isdigit, v))
        if len(cnpj_numeros) != 14:
            raise ValueError('CNPJ deve ter 14 dígitos')
        return cnpj_numeros


class EmpresaCreate(EmpresaBase):
    valor_contribuicao_sugerido: Decimal = Field(default=0.00, ge=0)
    nome_menu_sindicato: Optional[str] = Field('Sindicato', min_length=1, max_length=50)
    nome_sistema: Optional[str] = Field('ERP Sindicato', min_length=1, max_length=255)
    nome_botao_contribuicoes: Optional[str] = Field('Contribuições', min_length=1, max_length=50)
    nome_botao_minhas_contribuicoes: Optional[str] = Field('Minhas Contribuições', min_length=1, max_length=50)
    email_smtp: Optional[EmailStr] = None
    senha_smtp: Optional[str] = None
    servidor_smtp: Optional[str] = None
    porta_smtp: Optional[int] = Field(None, ge=1, le=65535)
    usar_tls: Optional[bool] = True
    logomarca_path: Optional[str] = None
    logomarca_sidebar_path: Optional[str] = None
    nome_desenvolvedor: Optional[str] = Field(None, max_length=255)
    email_contato: Optional[EmailStr] = None
    telefone_contato: Optional[str] = Field(None, max_length=20)
    comprovante_obrigatorio: Optional[bool] = Field(True, description="Se o comprovante é obrigatório nas contribuições")
    recaptcha_site_key: Optional[str] = Field(None, max_length=255, description="Chave pública do reCAPTCHA")
    recaptcha_secret_key: Optional[str] = Field(None, max_length=255, description="Chave secreta do reCAPTCHA")


class EmpresaUpdate(BaseModel):
    razao_social: Optional[str] = Field(None, min_length=3, max_length=255)
    nome_fantasia: Optional[str] = Field(None, min_length=3, max_length=255)
    cnpj: Optional[str] = Field(None, min_length=14, max_length=18)
    endereco: Optional[str] = Field(None, min_length=5)
    email: Optional[EmailStr] = None
    telefone: Optional[str] = Field(None, min_length=10, max_length=20)
    valor_contribuicao_sugerido: Optional[Decimal] = Field(None, ge=0)
    nome_menu_sindicato: Optional[str] = Field(None, min_length=1, max_length=50)
    nome_sistema: Optional[str] = Field(None, min_length=1, max_length=255)
    nome_botao_contribuicoes: Optional[str] = Field(None, min_length=1, max_length=50)
    nome_botao_minhas_contribuicoes: Optional[str] = Field(None, min_length=1, max_length=50)
    email_smtp: Optional[EmailStr] = None
    senha_smtp: Optional[str] = None
    servidor_smtp: Optional[str] = None
    porta_smtp: Optional[int] = Field(None, ge=1, le=65535)
    usar_tls: Optional[bool] = None
    logomarca_path: Optional[str] = None
    logomarca_sidebar_path: Optional[str] = None
    nome_desenvolvedor: Optional[str] = Field(None, max_length=255)
    email_contato: Optional[EmailStr] = None
    telefone_contato: Optional[str] = Field(None, max_length=20)
    comprovante_obrigatorio: Optional[bool] = Field(None, description="Se o comprovante é obrigatório nas contribuições")
    recaptcha_site_key: Optional[str] = Field(None, max_length=255, description="Chave pública do reCAPTCHA")
    recaptcha_secret_key: Optional[str] = Field(None, max_length=255, description="Chave secreta do reCAPTCHA")
    
    @validator('email_smtp', 'senha_smtp', 'servidor_smtp', 'nome_menu_sindicato', 'nome_sistema', 'nome_botao_contribuicoes', 'nome_botao_minhas_contribuicoes', 'logomarca_path', 'logomarca_sidebar_path', 'nome_desenvolvedor', 'email_contato', 'telefone_contato', 'recaptcha_site_key', 'recaptcha_secret_key', pre=True)
    def empty_str_to_none(cls, v):
        if v == '':
            return None
        return v


class EmpresaResponse(EmpresaBase):
    id: int
    valor_contribuicao_sugerido: Decimal
    nome_menu_sindicato: Optional[str] = 'Sindicato'
    nome_sistema: Optional[str] = 'ERP Sindicato'
    nome_botao_contribuicoes: Optional[str] = 'Contribuições'
    nome_botao_minhas_contribuicoes: Optional[str] = 'Minhas Contribuições'
    email_smtp: Optional[EmailStr] = None
    servidor_smtp: Optional[str] = None
    porta_smtp: Optional[int] = None
    usar_tls: Optional[bool] = None
    logomarca_path: Optional[str] = None
    logomarca_sidebar_path: Optional[str] = None
    nome_desenvolvedor: Optional[str] = None
    email_contato: Optional[EmailStr] = None
    telefone_contato: Optional[str] = None
    comprovante_obrigatorio: Optional[bool] = True
    recaptcha_site_key: Optional[str] = None
    recaptcha_secret_key: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

