from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_, text
from typing import Optional
from app.core.database import get_db
from app.models.campanha_evento import CampanhaEvento
from app.models.link_curto import LinkCurto
from app.models.usuario import Usuario
from app.models.sindicato import Sindicato
from app.models.categoria_contribuicao import CategoriaContribuicao
from app.models.forma_pagamento import FormaPagamento
from app.models.classe import Classe
from app.schemas.contribuicao_publica import (
    CampanhaPublicaResponse,
    ContribuicaoPublicaResponse,
    UsuarioPublicoResponse
)
from app.services.contribuicao_publica_service import (
    buscar_campanha_por_slug_token,
    processar_contribuicao_publica
)
from app.schemas.contribuicao_publica import ContribuicaoPublicaRequest
from app.utils.campanha import normalizar_categoria_ids
from decimal import Decimal
from datetime import date

router = APIRouter()


@router.get("/resolver/{codigo}")
def resolver_link_curto(
    codigo: str,
    db: Session = Depends(get_db)
):
    """Resolve código curto em slug e token da campanha (sem redirecionar)"""
    link_curto = db.query(LinkCurto).filter(LinkCurto.codigo == codigo).first()
    
    if not link_curto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Link curto não encontrado"
        )
    
    campanha = link_curto.campanha
    if not campanha or not campanha.slug or not campanha.link_token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campanha não encontrada"
        )
    
    # Verificar se campanha está ativa
    if campanha.status != "ativa":
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="Campanha encerrada"
        )
    
    return {
        "slug": campanha.slug,
        "token": campanha.link_token,
    }


@router.get("/dados/{slug}/{token}", response_model=CampanhaPublicaResponse)
def obter_dados_campanha(
    slug: str,
    token: str,
    db: Session = Depends(get_db)
):
    """Retorna os dados da campanha para o formulário público"""
    campanha = buscar_campanha_por_slug_token(db, slug, token)
    
    # Buscar empresa
    empresa = db.query(Sindicato).filter(Sindicato.id == campanha.empresa_id).first()
    if not empresa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empresa não encontrada"
        )
    
    # Buscar formas de pagamento ativas
    # Nota: A tabela formas_pagamento pode não ter a coluna empresa_id no banco
    # Usar SQL direto para evitar erro do SQLAlchemy tentando acessar coluna inexistente
    try:
        # Tentar com query normal primeiro (se empresa_id existe)
        formas_pagamento = db.query(FormaPagamento).filter(
            FormaPagamento.empresa_id == campanha.empresa_id,
            FormaPagamento.ativo == True
        ).all()
    except Exception:
        # Se falhar (coluna não existe), usar SQL direto para buscar apenas id, nome e ativo
        result = db.execute(text("SELECT id, nome, ativo FROM formas_pagamento WHERE ativo = true"))
        formas_pagamento_data = result.fetchall()
        # Criar objetos simples para compatibilidade
        formas_pagamento = [
            type('FormaPagamento', (), {'id': row[0], 'nome': row[1], 'ativo': row[2]})()
            for row in formas_pagamento_data
        ]
    
    # Buscar classes
    classes = db.query(Classe).filter(
        Classe.empresa_id == campanha.empresa_id,
        Classe.ativo == True
    ).all()
    
    # Buscar categorias: se a campanha tem categorias específicas, buscar essas categorias diretamente
    # Caso contrário, buscar todas as categorias da empresa ou globais
    categorias_ids_normalizados = normalizar_categoria_ids(campanha.categoria)
    if categorias_ids_normalizados and len(categorias_ids_normalizados) > 0:
        # Se a campanha tem categorias específicas definidas, buscar essas categorias diretamente por ID
        # Isso permite usar categorias de outras empresas se necessário
        categorias_ids_set = set(categorias_ids_normalizados)
        categorias = db.query(CategoriaContribuicao).filter(
            CategoriaContribuicao.ativo == True,
            CategoriaContribuicao.id.in_(categorias_ids_set)
        ).all()
    else:
        # Se não há categorias específicas, buscar categorias da empresa ou globais
        categorias = db.query(CategoriaContribuicao).filter(
            CategoriaContribuicao.ativo == True,
            or_(
                CategoriaContribuicao.empresa_id == campanha.empresa_id,
                CategoriaContribuicao.empresa_id.is_(None)
            )
        ).all()
    
    return CampanhaPublicaResponse(
        id=campanha.id,
        nome=campanha.nome,
        descricao=campanha.descricao,
        valor_padrao=campanha.valor_padrao,
        meta_valor=campanha.meta_valor,
        mostrar_progresso_meta=campanha.mostrar_progresso_meta,
        comprovante_obrigatorio=empresa.comprovante_obrigatorio,
        formas_pagamento=[{"id": fp.id, "nome": fp.nome} for fp in formas_pagamento],
        categorias=[{"id": c.id, "nome": c.nome} for c in categorias],
        classes=[{"id": c.id, "nome": c.nome} for c in classes]
    )


@router.get("/buscar-usuario/{slug}/{token}", response_model=UsuarioPublicoResponse)
def buscar_usuario_por_email(
    slug: str,
    token: str,
    email: str = Query(..., description="Email do usuário para buscar"),
    db: Session = Depends(get_db)
):
    """Busca dados do usuário por email para pré-preenchimento do formulário"""
    # Validar slug e token (buscar campanha)
    campanha = buscar_campanha_por_slug_token(db, slug, token)
    
    # Buscar usuário por email
    usuario = db.query(Usuario).filter(
        Usuario.email == email,
        Usuario.empresa_id == campanha.empresa_id
    ).first()
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário não encontrado"
        )
    
    return UsuarioPublicoResponse(
        nome=usuario.nome,
        cpf=usuario.cpf,
        telefone=usuario.telefone,
        endereco=usuario.endereco,
        data_nascimento=usuario.data_nascimento if hasattr(usuario, 'data_nascimento') else None,
        classe_id=usuario.classe_id,
        tem_classe=usuario.classe_id is not None
    )


@router.post("/contribuir/{slug}/{token}", response_model=ContribuicaoPublicaResponse)
async def contribuir_publico(
    slug: str,
    token: str,
    nome: str = Form(...),
    email: str = Form(...),
    cpf: str = Form(...),
    telefone: str = Form(...),
    endereco: str = Form(...),
    data_nascimento: Optional[str] = Form(None),
    classe_id: Optional[int] = Form(None),
    categoria_id: int = Form(...),
    valor: str = Form(...),
    data_pagamento: str = Form(...),
    forma_pagamento_id: Optional[int] = Form(None),
    observacoes: Optional[str] = Form(None),
    comprovante: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    """Endpoint público para enviar contribuição"""
    # Converter strings para tipos apropriados
    try:
        valor_decimal = Decimal(valor)
        data_pagamento_date = date.fromisoformat(data_pagamento) if data_pagamento else date.today()
        data_nascimento_date = date.fromisoformat(data_nascimento) if data_nascimento else None
    except (ValueError, TypeError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro ao processar dados: {str(e)}"
        )
    
    # Criar objeto de requisição
    dados = ContribuicaoPublicaRequest(
        nome=nome,
        email=email,
        cpf=cpf,
        telefone=telefone,
        endereco=endereco,
        data_nascimento=data_nascimento_date,
        classe_id=classe_id,
        categoria_id=categoria_id,
        valor=valor_decimal,
        data_pagamento=data_pagamento_date,
        forma_pagamento_id=forma_pagamento_id,
        observacoes=observacoes
    )
    
    # Processar contribuição
    contribuicao = await processar_contribuicao_publica(
        db=db,
        slug=slug,
        token=token,
        dados=dados,
        comprovante_file=comprovante
    )
    
    return ContribuicaoPublicaResponse(
        id=contribuicao.id,
        valor=contribuicao.valor,
        data_pagamento=contribuicao.data_pagamento,
        status=contribuicao.status,
        mensagem="Contribuição enviada com sucesso! Aguarde a aprovação."
    )

