from sqlalchemy.orm import Session
from sqlalchemy import or_
from fastapi import HTTPException, status, UploadFile
from decimal import Decimal
from datetime import date
from app.models.campanha_evento import CampanhaEvento
from app.models.usuario import Usuario
from app.models.contribuicao import Contribuicao, StatusContribuicao
from app.models.sindicato import Sindicato
from app.models.categoria_contribuicao import CategoriaContribuicao
from app.models.forma_pagamento import FormaPagamento
from app.models.classe import Classe
from app.schemas.contribuicao_publica import ContribuicaoPublicaRequest
from app.services.file_service import save_upload_file
from app.core.security import get_password_hash
from app.utils.validators import validar_cpf_cnpj
from app.utils.campanha import normalizar_categoria_ids
import re


def buscar_campanha_por_slug_token(db: Session, slug: str, token: str) -> CampanhaEvento:
    """Busca campanha por slug e token"""
    campanha = db.query(CampanhaEvento).filter(
        CampanhaEvento.slug == slug,
        CampanhaEvento.link_token == token,
        CampanhaEvento.status == "ativa"
    ).first()
    
    if not campanha:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campanha não encontrada ou inativa"
        )
    
    return campanha


def buscar_ou_criar_usuario(
    db: Session,
    email: str,
    nome: str,
    cpf: str,
    telefone: str,
    endereco: str,
    data_nascimento: date = None,
    classe_id: int = None,
    empresa_id: int = None
) -> Usuario:
    """Busca usuário por email ou cria um novo"""
    # Limpar CPF/CNPJ
    cpf_limpo = re.sub(r'\D', '', cpf)
    
    # Validar CPF/CNPJ
    valido, tipo = validar_cpf_cnpj(cpf_limpo)
    if not valido:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CPF/CNPJ inválido. Verifique os dígitos verificadores."
        )
    
    # Buscar usuário existente por email ou CPF
    usuario = db.query(Usuario).filter(
        (Usuario.email == email) | (Usuario.cpf == cpf_limpo)
    ).first()
    
    if usuario:
        # Atualizar dados se necessário
        usuario.nome = nome
        usuario.telefone = telefone
        usuario.endereco = endereco
        if data_nascimento and hasattr(usuario, 'data_nascimento'):
            usuario.data_nascimento = data_nascimento
        if classe_id and not usuario.classe_id:
            usuario.classe_id = classe_id
        if empresa_id and not usuario.empresa_id:
            usuario.empresa_id = empresa_id
        return usuario
    
    # Criar novo usuário (sem senha, precisará ser definida depois)
    novo_usuario = Usuario(
        nome=nome,
        email=email,
        cpf=cpf_limpo,
        telefone=telefone,
        endereco=endereco,
        data_nascimento=data_nascimento,
        classe_id=classe_id,
        empresa_id=empresa_id,
        senha_hash=get_password_hash("temp_password_" + cpf_limpo),  # Senha temporária
        pendente_aprovacao=True,
        ativo=True
    )
    
    db.add(novo_usuario)
    db.flush()
    return novo_usuario


async def processar_contribuicao_publica(
    db: Session,
    slug: str,
    token: str,
    dados: ContribuicaoPublicaRequest,
    comprovante_file: UploadFile = None
) -> Contribuicao:
    """Processa uma contribuição pública"""
    # Buscar campanha
    campanha = buscar_campanha_por_slug_token(db, slug, token)
    
    # Buscar empresa
    empresa = db.query(Sindicato).filter(Sindicato.id == campanha.empresa_id).first()
    if not empresa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empresa não encontrada"
        )
    
    # Verificar se comprovante é obrigatório
    if empresa.comprovante_obrigatorio and not comprovante_file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Comprovante de pagamento é obrigatório"
        )
    
    # Buscar ou criar usuário
    usuario = buscar_ou_criar_usuario(
        db=db,
        email=dados.email,
        nome=dados.nome,
        cpf=dados.cpf,
        telefone=dados.telefone,
        endereco=dados.endereco,
        data_nascimento=dados.data_nascimento,
        classe_id=dados.classe_id,
        empresa_id=campanha.empresa_id
    )
    
    # Verificar categoria: se a campanha tem categorias específicas, buscar diretamente por ID
    # Caso contrário, buscar categoria da empresa ou global
    categorias_ids_normalizados = normalizar_categoria_ids(campanha.categoria)
    if categorias_ids_normalizados and len(categorias_ids_normalizados) > 0:
        # Se a campanha tem categorias específicas, buscar a categoria diretamente por ID
        # (sem restrição de empresa, pois a lista da campanha já autoriza)
        categoria = db.query(CategoriaContribuicao).filter(
            CategoriaContribuicao.id == dados.categoria_id,
            CategoriaContribuicao.ativo == True
        ).first()
        
        if not categoria:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Categoria não encontrada ou inativa"
            )
        
        # Verificar se a categoria está na lista de categorias da campanha
        if dados.categoria_id not in categorias_ids_normalizados:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Categoria não disponível para esta campanha"
            )
    else:
        # Se não há categorias específicas, buscar categoria da empresa ou global
        categoria = db.query(CategoriaContribuicao).filter(
            CategoriaContribuicao.id == dados.categoria_id,
            CategoriaContribuicao.ativo == True,
            or_(
                CategoriaContribuicao.empresa_id == campanha.empresa_id,
                CategoriaContribuicao.empresa_id.is_(None)
            )
        ).first()
        
        if not categoria:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Categoria não encontrada ou inativa para esta empresa"
            )
    
    # Processar comprovante se fornecido
    comprovante_path = None
    comprovante_nome = None
    if comprovante_file:
        comprovante_path, comprovante_nome = await save_upload_file(comprovante_file, usuario.id)
    
    # Criar contribuição
    nova_contribuicao = Contribuicao(
        usuario_id=usuario.id,
        categoria_id=dados.categoria_id,
        valor=dados.valor,
        data_pagamento=dados.data_pagamento,
        comprovante_path=comprovante_path,
        comprovante_nome=comprovante_nome,
        status=StatusContribuicao.PENDENTE.value,
        observacoes=dados.observacoes,
        empresa_id=campanha.empresa_id,
        campanha_evento_id=campanha.id,
        forma_pagamento_id=dados.forma_pagamento_id
    )
    
    db.add(nova_contribuicao)
    db.commit()
    db.refresh(nova_contribuicao)
    
    return nova_contribuicao

