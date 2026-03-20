from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import date
import base64
import secrets
import string
from app.core.database import get_db
from app.api.deps import get_current_active_admin, get_current_user, get_optional_current_user
from app.models.campanha_evento import CampanhaEvento, StatusCampanha
from app.models.link_curto import LinkCurto
from app.models.usuario import Usuario
from app.models.sindicato import Sindicato
from app.schemas.campanha_evento import CampanhaEventoCreate, CampanhaEventoUpdate, CampanhaEventoResponse
from app.utils.slug import gerar_slug
from app.utils.token import gerar_token_seguro

router = APIRouter()


@router.get("", response_model=List[CampanhaEventoResponse])
def listar_campanhas(
    status_filter: Optional[str] = Query(None, description="Filtro de status: 'ativa' ou 'encerrada'"),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    incluir_padrao: bool = Query(True, description="Incluir campanha padrão"),
    db: Session = Depends(get_db),
    current_user: Optional[Usuario] = Depends(get_optional_current_user)
):
    """Listar campanhas/eventos"""
    query = db.query(CampanhaEvento)
    
    # Filtrar por empresa (se não for master, usar empresa do usuário)
    if current_user and not current_user.is_master:
        query = query.filter(CampanhaEvento.empresa_id == current_user.empresa_id)
    elif empresa_id is not None:
        query = query.filter(CampanhaEvento.empresa_id == empresa_id)
    
    # Filtrar por status
    if status_filter:
        query = query.filter(CampanhaEvento.status == status_filter)
    
    # Filtrar campanha padrão
    if not incluir_padrao:
        query = query.filter(CampanhaEvento.is_padrao == False)
    
    campanhas = query.order_by(CampanhaEvento.data_inicio.desc(), CampanhaEvento.nome).all()
    return campanhas


@router.get("/ativas", response_model=List[CampanhaEventoResponse])
def listar_campanhas_ativas(
    empresa_id: Optional[int] = Query(None, description="ID da empresa"),
    db: Session = Depends(get_db),
    current_user: Optional[Usuario] = Depends(get_optional_current_user),
):
    """
    Campanhas ativas.
    - Com usuário logado (não master): só da empresa do usuário (ignora mistura entre empresas).
    - Master: todas, ou filtra por empresa_id se informado.
    - Sem login: só filtra por empresa_id se informado; sem parâmetro, mantém lista ampla (ex.: telas públicas).
    """
    query = db.query(CampanhaEvento).filter(CampanhaEvento.status == StatusCampanha.ATIVA.value)

    if current_user:
        is_master = getattr(current_user, "is_master", False) or current_user.tipo_usuario_str == "master"
        if not is_master:
            uid_empresa = getattr(current_user, "empresa_id", None)
            if uid_empresa is not None:
                query = query.filter(CampanhaEvento.empresa_id == uid_empresa)
            else:
                query = query.filter(CampanhaEvento.id == -1)
        elif empresa_id is not None:
            query = query.filter(CampanhaEvento.empresa_id == empresa_id)
    elif empresa_id is not None:
        query = query.filter(CampanhaEvento.empresa_id == empresa_id)

    campanhas = query.order_by(CampanhaEvento.data_inicio.desc(), CampanhaEvento.nome).all()
    return campanhas


@router.get("/{campanha_id}", response_model=CampanhaEventoResponse)
def obter_campanha(
    campanha_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[Usuario] = Depends(get_optional_current_user)
):
    """Obter campanha por ID"""
    campanha = db.query(CampanhaEvento).filter(CampanhaEvento.id == campanha_id).first()
    
    if not campanha:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campanha não encontrada"
        )
    
    # Verificar se usuário tem permissão (se autenticado)
    if current_user and not current_user.is_master:
        if campanha.empresa_id != current_user.empresa_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Sem permissão para acessar esta campanha"
            )
    
    return campanha


@router.post("", response_model=CampanhaEventoResponse, status_code=status.HTTP_201_CREATED)
def criar_campanha(
    campanha_data: CampanhaEventoCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Criar nova campanha/evento (Admin apenas)"""
    # Determinar empresa_id
    empresa_id = campanha_data.empresa_id
    if not empresa_id:
        if current_user.is_master:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="empresa_id é obrigatório para usuários master"
            )
        empresa_id = current_user.empresa_id
    
    # Verificar se usuário tem permissão
    if not current_user.is_master and empresa_id != current_user.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para criar campanha nesta empresa"
        )
    
    # Gerar slug se não fornecido
    slug = campanha_data.slug
    if not slug:
        slug = gerar_slug(campanha_data.nome)
        # Garantir que o slug seja único
        contador = 1
        slug_base = slug
        while db.query(CampanhaEvento).filter(CampanhaEvento.slug == slug).first():
            slug = f"{slug_base}-{contador}"
            contador += 1
    
    # Gerar token se não fornecido
    link_token = campanha_data.link_token
    if not link_token:
        link_token = gerar_token_seguro()
        # Garantir que o token seja único
        while db.query(CampanhaEvento).filter(CampanhaEvento.link_token == link_token).first():
            link_token = gerar_token_seguro()
    
    # Criar campanha
    nova_campanha = CampanhaEvento(
        nome=campanha_data.nome,
        descricao=campanha_data.descricao,
        data_inicio=campanha_data.data_inicio,
        data_fim=campanha_data.data_fim,
        valor_padrao=campanha_data.valor_padrao,
        meta_valor=campanha_data.meta_valor,
        mostrar_progresso_meta=campanha_data.mostrar_progresso_meta if campanha_data.mostrar_progresso_meta is not None else False,
        bloquear_quando_meta_atingida=campanha_data.bloquear_quando_meta_atingida if campanha_data.bloquear_quando_meta_atingida is not None else False,
        categoria=campanha_data.categoria,
        empresa_id=empresa_id,
        slug=slug,
        link_token=link_token,
        status=StatusCampanha.ATIVA.value,
        is_padrao=False
    )
    
    db.add(nova_campanha)
    db.commit()
    db.refresh(nova_campanha)
    
    return nova_campanha


@router.put("/{campanha_id}", response_model=CampanhaEventoResponse)
def atualizar_campanha(
    campanha_id: int,
    campanha_data: CampanhaEventoUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Atualizar campanha/evento (Admin apenas)"""
    campanha = db.query(CampanhaEvento).filter(CampanhaEvento.id == campanha_id).first()
    
    if not campanha:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campanha não encontrada"
        )
    
    # Verificar permissão
    if not current_user.is_master and campanha.empresa_id != current_user.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para editar esta campanha"
        )
    
    # Atualizar campos
    update_data = campanha_data.dict(exclude_unset=True)
    
    # Gerar slug se não existir e nome foi alterado
    if 'nome' in update_data and not campanha.slug:
        slug = gerar_slug(update_data['nome'])
        contador = 1
        slug_base = slug
        while db.query(CampanhaEvento).filter(
            CampanhaEvento.slug == slug,
            CampanhaEvento.id != campanha_id
        ).first():
            slug = f"{slug_base}-{contador}"
            contador += 1
        update_data['slug'] = slug
    
    # Gerar link_token se não existir
    if not campanha.link_token:
        link_token = gerar_token_seguro()
        while db.query(CampanhaEvento).filter(
            CampanhaEvento.link_token == link_token,
            CampanhaEvento.id != campanha_id
        ).first():
            link_token = gerar_token_seguro()
        update_data['link_token'] = link_token
    
    for field, value in update_data.items():
        setattr(campanha, field, value)
    
    db.commit()
    db.refresh(campanha)
    
    return campanha


@router.delete("/{campanha_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_campanha(
    campanha_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Excluir campanha/evento (Admin apenas)"""
    campanha = db.query(CampanhaEvento).filter(CampanhaEvento.id == campanha_id).first()
    
    if not campanha:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campanha não encontrada"
        )
    
    # Verificar permissão
    if not current_user.is_master and campanha.empresa_id != current_user.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para excluir esta campanha"
        )
    
    # Não permitir excluir campanha padrão
    if campanha.is_padrao:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não é possível excluir a campanha padrão"
        )
    
    db.delete(campanha)
    db.commit()


@router.post("/{campanha_id}/encerrar", response_model=CampanhaEventoResponse)
def encerrar_campanha(
    campanha_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Encerrar campanha/evento (Admin apenas)"""
    campanha = db.query(CampanhaEvento).filter(CampanhaEvento.id == campanha_id).first()
    
    if not campanha:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campanha não encontrada"
        )
    
    # Verificar permissão
    if not current_user.is_master and campanha.empresa_id != current_user.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para encerrar esta campanha"
        )
    
    campanha.status = StatusCampanha.ENCERRADA.value
    db.commit()
    db.refresh(campanha)
    
    return campanha


@router.post("/{campanha_id}/reativar", response_model=CampanhaEventoResponse)
def reativar_campanha(
    campanha_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Reativar campanha/evento (Admin apenas)"""
    campanha = db.query(CampanhaEvento).filter(CampanhaEvento.id == campanha_id).first()
    
    if not campanha:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campanha não encontrada"
        )
    
    # Verificar permissão
    if not current_user.is_master and campanha.empresa_id != current_user.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para reativar esta campanha"
        )
    
    campanha.status = StatusCampanha.ATIVA.value
    db.commit()
    db.refresh(campanha)
    
    return campanha


@router.post("/{campanha_id}/definir-padrao", response_model=CampanhaEventoResponse)
def definir_campanha_padrao(
    campanha_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Definir campanha como padrão (Admin apenas)"""
    campanha = db.query(CampanhaEvento).filter(CampanhaEvento.id == campanha_id).first()
    
    if not campanha:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campanha não encontrada"
        )
    
    # Verificar permissão
    if not current_user.is_master and campanha.empresa_id != current_user.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para definir esta campanha como padrão"
        )
    
    # Remover padrão de outras campanhas da mesma empresa
    db.query(CampanhaEvento).filter(
        CampanhaEvento.empresa_id == campanha.empresa_id,
        CampanhaEvento.is_padrao == True,
        CampanhaEvento.id != campanha_id
    ).update({"is_padrao": False})
    
    # Definir esta campanha como padrão
    campanha.is_padrao = True
    db.commit()
    db.refresh(campanha)
    
    return campanha


def gerar_codigo_curto_unico(db: Session, tamanho: int = 32) -> str:
    """Gera um código curto único (alfanumérico)"""
    caracteres = string.ascii_letters + string.digits  # a-z, A-Z, 0-9
    while True:
        codigo = ''.join(secrets.choice(caracteres) for _ in range(tamanho))
        # Verificar se já existe
        if not db.query(LinkCurto).filter(LinkCurto.codigo == codigo).first():
            return codigo


@router.get("/{campanha_id}/link-curto")
def gerar_link_curto(
    campanha_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[Usuario] = Depends(get_optional_current_user)
):
    """Gerar link curto para a campanha"""
    campanha = db.query(CampanhaEvento).filter(CampanhaEvento.id == campanha_id).first()
    
    if not campanha:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campanha não encontrada"
        )
    
    # Verificar permissão (opcional, mas recomendado)
    if current_user and not current_user.is_master and campanha.empresa_id != current_user.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para acessar esta campanha"
        )
    
    if not campanha.slug or not campanha.link_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campanha não possui slug ou token. Salve a campanha primeiro."
        )
    
    # Verificar se já existe link curto para esta campanha
    link_curto_existente = db.query(LinkCurto).filter(LinkCurto.campanha_id == campanha_id).first()
    
    codigo_desejado = 32

    if link_curto_existente:
        # Se já existe mas é curto demais (versão antiga), regenerar e atualizar
        if not link_curto_existente.codigo or len(link_curto_existente.codigo) < codigo_desejado:
            codigo = gerar_codigo_curto_unico(db, tamanho=codigo_desejado)
            link_curto_existente.codigo = codigo
            db.commit()
        else:
            codigo = link_curto_existente.codigo
    else:
        # Gerar novo código curto único (32 caracteres) -> link final ~55-105 chars dependendo do domínio
        codigo = gerar_codigo_curto_unico(db, tamanho=codigo_desejado)
        # Criar registro no banco
        novo_link = LinkCurto(codigo=codigo, campanha_id=campanha_id)
        db.add(novo_link)
        db.commit()
        db.refresh(novo_link)
    
    # Retornar link curto (apenas path) para o frontend montar com window.location.origin
    link_path = f"/c/{codigo}"
    
    return {
        "link_curto": link_path,
        "codigo": codigo,
        "link_completo": f"/contribuir/{campanha.slug}/{campanha.link_token}"
    }

