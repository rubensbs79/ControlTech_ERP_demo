from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import date
from decimal import Decimal


class ContribuicaoPublicaRequest(BaseModel):
    """Schema para requisição de contribuição pública"""
    nome: str = Field(..., min_length=3, max_length=255)
    email: EmailStr
    cpf: str = Field(..., min_length=11, max_length=18)
    telefone: str = Field(..., min_length=10, max_length=20)
    endereco: str = Field(..., min_length=5)
    data_nascimento: Optional[date] = None
    classe_id: Optional[int] = None
    categoria_id: int
    valor: Decimal = Field(..., gt=0)
    data_pagamento: date
    forma_pagamento_id: Optional[int] = None
    observacoes: Optional[str] = None


class UsuarioPublicoResponse(BaseModel):
    """Schema para retornar dados do usuário para pré-preenchimento do formulário"""
    nome: str
    cpf: str
    telefone: str
    endereco: str
    data_nascimento: Optional[date] = None
    classe_id: Optional[int] = None
    tem_classe: bool = False

    class Config:
        from_attributes = True


class CampanhaPublicaResponse(BaseModel):
    """Schema para retornar dados da campanha no link público"""
    id: int
    nome: str
    descricao: Optional[str] = None
    valor_padrao: Optional[Decimal] = None
    meta_valor: Optional[Decimal] = None
    mostrar_progresso_meta: bool = False
    comprovante_obrigatorio: bool = True
    formas_pagamento: list = []
    categorias: list = []
    classes: list = []

    class Config:
        from_attributes = True


class ContribuicaoPublicaResponse(BaseModel):
    """Schema para resposta após contribuição pública"""
    id: int
    valor: Decimal
    data_pagamento: date
    status: str
    mensagem: str

    class Config:
        from_attributes = True

