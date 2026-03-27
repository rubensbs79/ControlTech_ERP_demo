from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import OperationalError
from sqlalchemy import and_, func
from datetime import date, datetime, timezone
from decimal import Decimal
from app.core.database import get_db
from app.schemas.contribuicao import (
    ContribuicaoCreate,
    ContribuicaoUpdate,
    ContribuicaoResponse,
    ContribuicaoConciliar,
    ContaReceberVinculoOpcao,
)
from app.api.deps import get_current_user, get_current_active_admin, get_optional_current_user
from app.api.tenant_scope import empresa_id_master_ou_parametro
from app.models.contribuicao import Contribuicao, StatusContribuicao
from app.models.conta_receber import ContaReceber
from app.models.usuario import Usuario
from app.models.categoria_contribuicao import CategoriaContribuicao
from app.models.sindicato import Sindicato
from app.models.campanha_evento import CampanhaEvento
from app.services.file_service import save_upload_file, delete_file
from app.services.log_service import criar_log_exclusao_contribuicao
from app.services.log_alteracao_service import criar_log_alteracao_contribuicao
from app.services.recibo_service import (
    gerar_recibo_contribuicao,
    montar_referencia_tabela_conta_receber,
)
from app.services.contribuicao_conta_receber_conciliacao import (
    resolver_e_baixar_conta_receber_na_conciliacao,
)
from app.services.email_service import enviar_email_recibo_contribuicao
from fastapi.responses import StreamingResponse
import io

router = APIRouter()


@router.get("", response_model=List[ContribuicaoResponse])
def listar_contribuicoes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    status_filter: Optional[StatusContribuicao] = None,
    categoria_id: Optional[int] = None,
    usuario_id: Optional[int] = None,
    data_inicio: Optional[date] = None,
    data_fim: Optional[date] = None,
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    campanha_evento_id: Optional[int] = Query(None, description="ID da campanha/evento"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Listar todas as contribuições (Admin apenas)"""
    query = db.query(Contribuicao)
    
    # Filtrar por empresa
    # Verificar se é master de múltiplas formas
    is_master = (
        getattr(current_user, 'is_master', False) or 
        (hasattr(current_user, 'tipo_usuario') and str(current_user.tipo_usuario).lower() == "master") or
        (hasattr(current_user, 'tipo_usuario_str') and str(current_user.tipo_usuario_str).lower() == "master")
    )
    
    if is_master:
        eid = empresa_id_master_ou_parametro(db, current_user, empresa_id)
        if eid is not None:
            query = query.filter(Contribuicao.empresa_id == int(eid))
        # Sem empresa explícita e várias no sistema: não filtra (master vê todas)
    else:
        # Usuário normal vê apenas contribuições de sua empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            query = query.filter(Contribuicao.empresa_id == empresa_id_user)
        else:
            # Fallback: contribuições sem empresa_id (compatibilidade)
            query = query.filter((Contribuicao.empresa_id == None) | (Contribuicao.empresa_id == 1))
    
    if status_filter:
        query = query.filter(Contribuicao.status == status_filter.value if isinstance(status_filter, StatusContribuicao) else status_filter)
    
    if categoria_id:
        query = query.filter(Contribuicao.categoria_id == categoria_id)
    
    if usuario_id:
        query = query.filter(Contribuicao.usuario_id == usuario_id)
    
    if data_inicio:
        query = query.filter(Contribuicao.data_pagamento >= data_inicio)
    
    if data_fim:
        query = query.filter(Contribuicao.data_pagamento <= data_fim)
    
    # Filtrar por campanha/evento
    if campanha_evento_id is not None:
        query = query.filter(Contribuicao.campanha_evento_id == campanha_evento_id)
    
    contribuicoes = query.options(
        joinedload(Contribuicao.usuario),
        joinedload(Contribuicao.categoria),
        joinedload(Contribuicao.campanha_evento),
        joinedload(Contribuicao.conta_receber),
    ).order_by(Contribuicao.created_at.desc()).offset(skip).limit(limit).all()
    
    return contribuicoes


@router.get("/pendentes", response_model=List[ContribuicaoResponse])
def listar_pendentes(
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Listar contribuições pendentes (Admin apenas)"""
    query = db.query(Contribuicao).filter(
        Contribuicao.status == StatusContribuicao.PENDENTE.value
    )
    
    # Filtrar por empresa
    is_master = getattr(current_user, 'is_master', False) or current_user.tipo_usuario_str == "master"
    
    if is_master:
        eid = empresa_id_master_ou_parametro(db, current_user, empresa_id)
        if eid is not None:
            query = query.filter(Contribuicao.empresa_id == int(eid))
    else:
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            query = query.filter(Contribuicao.empresa_id == empresa_id_user)
        else:
            query = query.filter((Contribuicao.empresa_id == None) | (Contribuicao.empresa_id == 1))
    
    contribuicoes = query.options(
        joinedload(Contribuicao.usuario),
        joinedload(Contribuicao.categoria),
        joinedload(Contribuicao.campanha_evento),
        joinedload(Contribuicao.conta_receber),
    ).order_by(Contribuicao.created_at.desc()).all()
    return contribuicoes


@router.get("/minhas", response_model=List[ContribuicaoResponse])
def listar_minhas_contribuicoes(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Listar próprias contribuições"""
    try:
        contribuicoes = db.query(Contribuicao).options(
            joinedload(Contribuicao.usuario),
            joinedload(Contribuicao.categoria),
            joinedload(Contribuicao.campanha_evento),
            joinedload(Contribuicao.conta_receber),
        ).filter(
            Contribuicao.usuario_id == current_user.id
        ).order_by(Contribuicao.created_at.desc()).all()
        return contribuicoes
    except Exception as e:
        import logging
        logging.error(f"Erro ao listar contribuições do usuário {current_user.id}: {str(e)}")
        import traceback
        logging.error(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao carregar contribuições: {str(e)}"
        )


@router.get("/contas-receber-para-vinculo", response_model=List[ContaReceberVinculoOpcao])
def listar_contas_receber_para_vinculo(
    campanha_evento_id: int = Query(..., description="Campanha/evento da contribuição (deve coincidir com a parcela)"),
    usuario_id: Optional[int] = Query(
        None,
        description="Apenas admin/master: lista parcelas deste usuário (padrão: usuário logado)",
    ),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    """Parcelas em aberto do mesmo cliente e mesma campanha para vincular à nova contribuição."""
    cliente_id = current_user.id
    if usuario_id is not None:
        tq = (current_user.tipo_usuario_str or "").lower()
        is_master_q = getattr(current_user, "is_master", False) or tq == "master"
        if tq != "admin" and not is_master_q:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Apenas administradores ou master podem consultar parcelas de outro usuário",
            )
        cliente_id = usuario_id

    u = db.query(Usuario).filter(Usuario.id == cliente_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    empresa_id = getattr(u, "empresa_id", None)
    if not empresa_id:
        primeira = db.query(Sindicato).order_by(Sindicato.id).first()
        empresa_id = primeira.id if primeira else None
    if not empresa_id:
        return []

    camp = db.query(CampanhaEvento).filter(CampanhaEvento.id == campanha_evento_id).first()
    if not camp:
        raise HTTPException(status_code=404, detail="Campanha/Evento não encontrada")
    if int(camp.empresa_id) != int(empresa_id):
        raise HTTPException(status_code=400, detail="Campanha não pertence à empresa do usuário")

    q = (
        db.query(ContaReceber)
        .filter(
            ContaReceber.cliente_usuario_id == cliente_id,
            ContaReceber.empresa_id == empresa_id,
            ContaReceber.campanha_evento_id == campanha_evento_id,
            ContaReceber.status_operacional == "ativo",
        )
        .order_by(ContaReceber.data_vencimento.asc(), ContaReceber.id.asc())
    )
    rows = q.all()
    out: List[ContaReceberVinculoOpcao] = []
    for cr in rows:
        aberto = cr.valor_aberto if cr.valor_aberto is not None else Decimal("0")
        if aberto <= Decimal("0.00"):
            continue
        out.append(
            ContaReceberVinculoOpcao(
                id=cr.id,
                documento_numero=cr.documento_numero,
                parcelamento_grupo_id=cr.parcelamento_grupo_id,
                parcela_numero=cr.parcela_numero,
                total_parcelas=cr.total_parcelas,
                data_vencimento=cr.data_vencimento,
                valor_aberto=Decimal(aberto),
                valor_final=Decimal(cr.valor_final if cr.valor_final is not None else 0),
                campanha_evento_id=cr.campanha_evento_id,
            )
        )
    return out


@router.get("/{contribuicao_id}", response_model=ContribuicaoResponse)
def obter_contribuicao(
    contribuicao_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter contribuição por ID"""
    contribuicao = db.query(Contribuicao).options(
        joinedload(Contribuicao.usuario),
        joinedload(Contribuicao.categoria),
        joinedload(Contribuicao.campanha_evento),
        joinedload(Contribuicao.conta_receber),
    ).filter(Contribuicao.id == contribuicao_id).first()
    
    if not contribuicao:
        raise HTTPException(status_code=404, detail="Contribuição não encontrada")
    
    # Verificar permissões
    tipo_usuario = current_user.tipo_usuario_str.lower() if current_user.tipo_usuario_str else ""
    is_master = (
        getattr(current_user, 'is_master', False) or
        tipo_usuario == "master"
    )
    is_admin = tipo_usuario == "admin"
    is_gerente = tipo_usuario == "gerente"
    
    # Master pode ver todas as contribuições
    if is_master:
        return contribuicao
    
    # Admin e gerente podem ver contribuições da mesma empresa
    if is_admin or is_gerente:
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user and contribuicao.empresa_id == empresa_id_user:
            return contribuicao
        elif not empresa_id_user:
            # Fallback: se admin/gerente não tem empresa_id, pode ver todas (compatibilidade)
            return contribuicao
        else:
            raise HTTPException(status_code=403, detail="Acesso negado. Esta contribuição pertence a outra empresa.")
    
    # Usuário comum só pode ver suas próprias contribuições
    if contribuicao.usuario_id != current_user.id:
        raise HTTPException(status_code=403, detail="Acesso negado. Você só pode ver suas próprias contribuições.")
    
    return contribuicao


@router.post("", response_model=ContribuicaoResponse, status_code=status.HTTP_201_CREATED)
async def criar_contribuicao(
    categoria_id: int = Form(...),
    valor: Decimal = Form(...),
    data_pagamento: date = Form(...),
    observacoes: Optional[str] = Form(None),
    comprovante: Optional[UploadFile] = File(None),
    usuario_id: Optional[int] = Form(None),
    campanha_evento_id: Optional[int] = Form(None),
    conta_receber_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Criar nova contribuição
    
    Se usuario_id for fornecido e o usuário atual for admin ou master, a contribuição será vinculada ao usuario_id.
    Caso contrário, será vinculada ao usuário atual.
    """
    # Determinar o usuário da contribuição
    tipo = (current_user.tipo_usuario_str or "").lower()
    is_master = getattr(current_user, "is_master", False) or tipo == "master"
    is_admin = tipo == "admin"
    pode_cadastrar_para_outro = is_admin or is_master

    if usuario_id is not None:
        if not pode_cadastrar_para_outro:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Apenas administradores ou usuário master podem cadastrar contribuições para outros usuários",
            )
        
        # Validar se o usuário existe e está ativo
        usuario_destino = db.query(Usuario).filter(Usuario.id == usuario_id).first()
        if not usuario_destino:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")
        if not usuario_destino.ativo:
            raise HTTPException(status_code=400, detail="Não é possível cadastrar contribuição para usuário inativo")
        
        usuario_id_final = usuario_id
    else:
        usuario_id_final = current_user.id
    
    # Validar categoria
    categoria = db.query(CategoriaContribuicao).filter(
        CategoriaContribuicao.id == categoria_id,
        CategoriaContribuicao.ativo == True
    ).first()
    
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoria não encontrada ou inativa")
    
    # Validar valor
    if valor <= 0:
        raise HTTPException(status_code=400, detail="Valor deve ser maior que zero")
    
    # Determinar empresa_id da contribuição (precisa ser feito antes de validar comprovante)
    # Se for admin criando para outro usuário, usar empresa do usuário destino
    # Caso contrário, usar empresa do usuário atual
    if usuario_id is not None:
        usuario_destino_temp = db.query(Usuario).filter(Usuario.id == usuario_id).first()
        empresa_id_contribuicao = getattr(usuario_destino_temp, 'empresa_id', None) if usuario_destino_temp else None
    else:
        empresa_id_contribuicao = getattr(current_user, 'empresa_id', None)
    
    # Se não tiver empresa_id, usar primeira empresa (compatibilidade)
    if not empresa_id_contribuicao:
        primeira_empresa = db.query(Sindicato).order_by(Sindicato.id).first()
        if primeira_empresa:
            empresa_id_contribuicao = primeira_empresa.id
    
    # Verificar se comprovante é obrigatório para esta empresa
    sindicato = db.query(Sindicato).filter(Sindicato.id == empresa_id_contribuicao).first()
    comprovante_obrigatorio = getattr(sindicato, 'comprovante_obrigatorio', True) if sindicato else True
    
    # Validar comprovante (obrigatório ou opcional conforme configuração)
    if comprovante_obrigatorio:
        if not comprovante or not comprovante.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Comprovante é obrigatório"
            )
    
    # Processar arquivo (usar o ID do usuário que está criando, não o destino)
    comprovante_path = None
    comprovante_nome = None
    
    if comprovante and comprovante.filename:
        try:
            comprovante_path, comprovante_nome = await save_upload_file(comprovante, current_user.id)
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao processar arquivo: {str(e)}"
            )
    
    # Validar campanha_evento_id se fornecido
    campanha_evento_id_final = None
    if campanha_evento_id is not None:
        from app.models.campanha_evento import CampanhaEvento, StatusCampanha
        campanha = db.query(CampanhaEvento).filter(CampanhaEvento.id == campanha_evento_id).first()
        if not campanha:
            raise HTTPException(status_code=404, detail="Campanha/Evento não encontrada")
        if campanha.status != StatusCampanha.ATIVA.value:
            raise HTTPException(status_code=400, detail="Não é possível vincular a campanha encerrada")
        if campanha.empresa_id != empresa_id_contribuicao:
            raise HTTPException(status_code=400, detail="Campanha não pertence à mesma empresa")
        campanha_evento_id_final = campanha_evento_id
    
    # Se não tiver campanha_evento_id, usar campanha padrão da empresa
    if campanha_evento_id_final is None:
        from app.models.campanha_evento import CampanhaEvento
        campanha_padrao = db.query(CampanhaEvento).filter(
            CampanhaEvento.empresa_id == empresa_id_contribuicao,
            CampanhaEvento.is_padrao == True
        ).first()
        if campanha_padrao:
            campanha_evento_id_final = campanha_padrao.id
    
    conta_receber_id_final = None
    if conta_receber_id is not None:
        if not campanha_evento_id_final:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Informe a campanha/evento para vincular a uma parcela de contas a receber.",
            )
        cr = db.query(ContaReceber).filter(ContaReceber.id == conta_receber_id).first()
        if not cr:
            raise HTTPException(status_code=404, detail="Parcela (conta a receber) não encontrada")
        if cr.cliente_usuario_id != usuario_id_final:
            raise HTTPException(
                status_code=400,
                detail="A parcela não pertence ao mesmo usuário desta contribuição.",
            )
        if int(cr.empresa_id) != int(empresa_id_contribuicao):
            raise HTTPException(status_code=400, detail="A parcela não pertence à mesma empresa")
        if cr.campanha_evento_id is None or int(cr.campanha_evento_id) != int(campanha_evento_id_final):
            raise HTTPException(
                status_code=400,
                detail="A parcela deve ser da mesma campanha/evento selecionada na contribuição.",
            )
        if cr.status_operacional != "ativo":
            raise HTTPException(status_code=400, detail="Esta parcela não está ativa para vínculo")
        aberto = Decimal(cr.valor_aberto if cr.valor_aberto is not None else 0)
        if aberto <= Decimal("0.00"):
            raise HTTPException(status_code=400, detail="Esta parcela não possui saldo em aberto")
        if valor > aberto + Decimal("0.02"):
            raise HTTPException(
                status_code=400,
                detail=(
                    f"O valor da contribuição (R$ {valor}) não pode ser maior que o saldo em aberto "
                    f"da parcela (R$ {aberto})."
                ),
            )
        conta_receber_id_final = int(conta_receber_id)

    # Criar contribuição
    try:
        # Garantir que o status seja sempre PENDENTE na criação
        contribuicao = Contribuicao(
            usuario_id=usuario_id_final,
            categoria_id=categoria_id,
            valor=valor,
            data_pagamento=data_pagamento,
            comprovante_path=comprovante_path,
            comprovante_nome=comprovante_nome,
            observacoes=observacoes,
            status=StatusContribuicao.PENDENTE.value,  # Sempre pendente na criação
            empresa_id=empresa_id_contribuicao,
            campanha_evento_id=campanha_evento_id_final,
            conta_receber_id=conta_receber_id_final,
        )
        
        db.add(contribuicao)
        db.commit()
        db.refresh(contribuicao)
        
        # Carregar relacionamentos
        contribuicao = db.query(Contribuicao).options(
            joinedload(Contribuicao.usuario),
            joinedload(Contribuicao.categoria),
            joinedload(Contribuicao.campanha_evento),
            joinedload(Contribuicao.conta_receber),
        ).filter(Contribuicao.id == contribuicao.id).first()
        
        return contribuicao
    except OperationalError as e:
        db.rollback()
        if comprovante_path:
            from app.services.file_service import delete_file
            delete_file(comprovante_path)
        msg = str(e)
        if "conta_receber_id" in msg or "Unknown column" in msg:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=(
                    "Banco desatualizado: falta a coluna conta_receber_id em contribuicoes. "
                    "Reinicie o backend (a API tenta criar a coluna na subida) ou execute o script "
                    "backend/scripts/add_contribuicao_conta_receber_id.sql. "
                    f"Detalhe: {msg}"
                ),
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro no banco ao criar contribuição: {msg}",
        )
    except Exception as e:
        db.rollback()
        # Deletar arquivo se foi salvo mas falhou ao criar contribuição
        if comprovante_path:
            from app.services.file_service import delete_file
            delete_file(comprovante_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar contribuição: {str(e)}"
        )


@router.put("/{contribuicao_id}", response_model=ContribuicaoResponse)
def atualizar_contribuicao(
    contribuicao_id: int,
    contribuicao_data: ContribuicaoUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Atualizar contribuição (Admin e Master apenas). 
    Master e Admin podem alterar categoria e campanha mesmo em contribuições já aprovadas."""
    contribuicao = db.query(Contribuicao).options(
        joinedload(Contribuicao.categoria),
        joinedload(Contribuicao.campanha_evento),
        joinedload(Contribuicao.conta_receber),
    ).filter(Contribuicao.id == contribuicao_id).first()
    
    if not contribuicao:
        raise HTTPException(status_code=404, detail="Contribuição não encontrada")
    
    update_data = contribuicao_data.dict(exclude_unset=True)
    
    # Campos permitidos apenas para categoria e campanha em contribuições já aprovadas
    campos_restritos = {'categoria_id', 'campanha_evento_id'}
    campos_alterados = set(update_data.keys())
    campos_outros = campos_alterados - campos_restritos
    
    # Se está tentando alterar outros campos além de categoria/campanha em contribuição já aprovada
    if contribuicao.status != StatusContribuicao.PENDENTE.value and campos_outros:
        raise HTTPException(
            status_code=400, 
            detail="Não é possível editar outros campos além de categoria e campanha em contribuição já conciliada"
        )
    
    # Verificar se é master ou admin
    is_master = (
        getattr(current_user, 'is_master', False) or 
        (hasattr(current_user, 'tipo_usuario') and str(current_user.tipo_usuario).lower() == "master") or
        (hasattr(current_user, 'tipo_usuario_str') and str(current_user.tipo_usuario_str).lower() == "master")
    )
    is_admin = (
        hasattr(current_user, 'tipo_usuario_str') and 
        str(current_user.tipo_usuario_str).lower() == "admin"
    )
    
    # Armazenar valores antigos para log
    categoria_antiga_id = contribuicao.categoria_id
    categoria_antiga_nome = contribuicao.categoria.nome if contribuicao.categoria else None
    campanha_antiga_id = contribuicao.campanha_evento_id
    campanha_antiga_nome = contribuicao.campanha_evento.nome if contribuicao.campanha_evento else None
    
    # Validar categoria se fornecida
    if "categoria_id" in update_data:
        categoria_nova = db.query(CategoriaContribuicao).filter(
            CategoriaContribuicao.id == update_data["categoria_id"],
            CategoriaContribuicao.ativo == True
        ).first()
        if not categoria_nova:
            raise HTTPException(status_code=404, detail="Categoria não encontrada ou inativa")
        
        # Registrar log se categoria foi alterada
        if categoria_antiga_id != update_data["categoria_id"]:
            criar_log_alteracao_contribuicao(
                db=db,
                contribuicao_id=contribuicao.id,
                campo_alterado="categoria_id",
                valor_anterior=categoria_antiga_id,
                valor_novo=update_data["categoria_id"],
                valor_anterior_label=categoria_antiga_nome,
                valor_novo_label=categoria_nova.nome,
                alterado_por=current_user.id,
                motivo=f"Alteração de categoria por {'master' if is_master else 'admin'}"
            )
    
    # Validar campanha_evento_id se fornecida
    if "campanha_evento_id" in update_data:
        campanha_nova = None
        campanha_evento_id_novo = update_data["campanha_evento_id"]
        
        # Permitir None (remover campanha) ou validar se fornecida
        if campanha_evento_id_novo is not None:
            from app.models.campanha_evento import CampanhaEvento, StatusCampanha
            campanha_nova = db.query(CampanhaEvento).filter(
                CampanhaEvento.id == campanha_evento_id_novo
            ).first()
            if not campanha_nova:
                raise HTTPException(status_code=404, detail="Campanha/Evento não encontrada")
            if campanha_nova.status != StatusCampanha.ATIVA.value:
                raise HTTPException(status_code=400, detail="Não é possível vincular a campanha encerrada")
            if campanha_nova.empresa_id != contribuicao.empresa_id:
                raise HTTPException(status_code=400, detail="Campanha não pertence à mesma empresa")
        
        # Registrar log se campanha foi alterada (incluindo mudança para None)
        if campanha_antiga_id != campanha_evento_id_novo:
            criar_log_alteracao_contribuicao(
                db=db,
                contribuicao_id=contribuicao.id,
                campo_alterado="campanha_evento_id",
                valor_anterior=campanha_antiga_id,
                valor_novo=campanha_evento_id_novo,
                valor_anterior_label=campanha_antiga_nome,
                valor_novo_label=campanha_nova.nome if campanha_nova else None,
                alterado_por=current_user.id,
                motivo=f"Alteração de campanha/evento por {'master' if is_master else 'admin'}"
            )
    
    # Aplicar alterações
    for key, value in update_data.items():
        setattr(contribuicao, key, value)
    
    db.commit()
    db.refresh(contribuicao)
    
    # Carregar relacionamentos
    contribuicao = db.query(Contribuicao).options(
        joinedload(Contribuicao.usuario),
        joinedload(Contribuicao.categoria),
        joinedload(Contribuicao.campanha_evento),
        joinedload(Contribuicao.conta_receber),
    ).filter(Contribuicao.id == contribuicao.id).first()
    
    return contribuicao


@router.delete("/{contribuicao_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_contribuicao(
    contribuicao_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Excluir contribuição (Admin apenas)"""
    # Carregar contribuição com relacionamentos
    contribuicao = db.query(Contribuicao).options(
        joinedload(Contribuicao.usuario),
        joinedload(Contribuicao.categoria),
        joinedload(Contribuicao.campanha_evento),
        joinedload(Contribuicao.conta_receber),
    ).filter(Contribuicao.id == contribuicao_id).first()
    
    if not contribuicao:
        raise HTTPException(status_code=404, detail="Contribuição não encontrada")
    
    try:
        # Criar log antes de excluir
        criar_log_exclusao_contribuicao(
            db=db,
            contribuicao=contribuicao,
            excluido_por=current_user.id,
            motivo=None
        )
        
        # Deletar arquivo se existir
        if contribuicao.comprovante_path:
            delete_file(contribuicao.comprovante_path)
        
        # Excluir registro
        db.delete(contribuicao)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao excluir contribuição: {str(e)}"
        )
    
    return None


@router.post("/{contribuicao_id}/conciliar", response_model=ContribuicaoResponse)
def conciliar_contribuicao(
    contribuicao_id: int,
    conciliacao_data: ContribuicaoConciliar,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Conciliar (aprovar/reprovar) contribuição (Admin apenas)"""
    # Carregar contribuição com relacionamentos
    contribuicao = db.query(Contribuicao).options(
        joinedload(Contribuicao.usuario),
        joinedload(Contribuicao.categoria),
        joinedload(Contribuicao.campanha_evento),
        joinedload(Contribuicao.conta_receber),
    ).filter(Contribuicao.id == contribuicao_id).first()
    
    if not contribuicao:
        raise HTTPException(status_code=404, detail="Contribuição não encontrada")
    
    if contribuicao.status != StatusContribuicao.PENDENTE.value:
        raise HTTPException(status_code=400, detail="Contribuição já foi conciliada")
    
    # Validar observações para reprovação
    if conciliacao_data.status == StatusContribuicao.REPROVADO and not conciliacao_data.observacoes:
        raise HTTPException(status_code=400, detail="Observações são obrigatórias ao reprovar")

    if conciliacao_data.status == StatusContribuicao.REPROVADO:
        contribuicao.status = conciliacao_data.status.value
        contribuicao.observacoes = conciliacao_data.observacoes or contribuicao.observacoes
        contribuicao.conciliado_por = current_user.id
        contribuicao.data_conciliacao = datetime.now(timezone.utc)
        db.commit()
        db.refresh(contribuicao)
        contribuicao = db.query(Contribuicao).options(
            joinedload(Contribuicao.usuario),
            joinedload(Contribuicao.categoria),
            joinedload(Contribuicao.campanha_evento),
            joinedload(Contribuicao.conta_receber),
        ).filter(Contribuicao.id == contribuicao_id).first()
        return contribuicao

    # Aprovação: movimenta contas a receber antes de gravar status (um único commit)
    try:
        resolver_e_baixar_conta_receber_na_conciliacao(
            db,
            contribuicao,
            conciliacao_data.conta_receber_id,
            conciliacao_data.criar_novo_titulo_contas_receber,
            conciliacao_data.omitir_movimentacao_contas_receber,
            current_user,
            recorrencia_ativa=conciliacao_data.recorrencia_ativa,
            total_parcelas_titulo=conciliacao_data.total_parcelas_titulo,
            vencimentos_demais_parcelas=conciliacao_data.vencimentos_demais_parcelas,
        )
    except HTTPException:
        db.rollback()
        raise

    contribuicao.status = StatusContribuicao.APROVADO.value
    contribuicao.observacoes = conciliacao_data.observacoes or contribuicao.observacoes
    contribuicao.conciliado_por = current_user.id
    contribuicao.data_conciliacao = datetime.now(timezone.utc)

    db.commit()
    db.refresh(contribuicao)

    # Se aprovada, gerar e enviar recibo por email
    if contribuicao.status == StatusContribuicao.APROVADO.value:
        try:
            sindicato = db.query(Sindicato).first()
            if sindicato and contribuicao.usuario:
                ref_tabela = None
                if contribuicao.conta_receber_id:
                    ref_tabela = montar_referencia_tabela_conta_receber(
                        db,
                        contribuicao.conta_receber_id,
                        contribuicao.data_pagamento,
                    )
                # Gerar recibo
                recibo_buffer = gerar_recibo_contribuicao(
                    nome_contribuinte=contribuicao.usuario.nome,
                    cpf_contribuinte=contribuicao.usuario.cpf,
                    data_contribuicao=contribuicao.data_pagamento,
                    valor_contribuicao=contribuicao.valor,
                    nome_empresa=sindicato.nome_fantasia or sindicato.razao_social,
                    cnpj_empresa=sindicato.cnpj,
                    endereco_empresa=sindicato.endereco,
                    data_emissao=contribuicao.data_conciliacao.date() if contribuicao.data_conciliacao else None,
                    logo_path=sindicato.logomarca_path,
                    referencia_tabela_ar=ref_tabela,
                )
                
                # Enviar email com recibo
                data_contrib_formatada = contribuicao.data_pagamento.strftime('%d/%m/%Y')
                valor_formatado = f"R$ {contribuicao.valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                
                enviar_email_recibo_contribuicao(
                    db=db,
                    email_contribuinte=contribuicao.usuario.email,
                    nome_contribuinte=contribuicao.usuario.nome,
                    recibo_buffer=recibo_buffer,
                    data_contribuicao=data_contrib_formatada,
                    valor_contribuicao=valor_formatado,
                    nome_empresa=sindicato.nome_fantasia or sindicato.razao_social,
                    referencia_tabela_ar=ref_tabela,
                )
        except Exception as e:
            # Log do erro mas não falhar a aprovação
            print(f"Erro ao gerar/enviar recibo: {str(e)}")
    
    # Carregar relacionamentos para resposta
    contribuicao = db.query(Contribuicao).options(
        joinedload(Contribuicao.usuario),
        joinedload(Contribuicao.categoria),
        joinedload(Contribuicao.campanha_evento),
        joinedload(Contribuicao.conta_receber),
    ).filter(Contribuicao.id == contribuicao_id).first()
    
    return contribuicao


@router.get("/{contribuicao_id}/recibo")
def obter_recibo_contribuicao(
    contribuicao_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obter recibo de contribuição aprovada"""
    from app.models.sindicato import Sindicato
    
    # Carregar contribuição com relacionamentos
    contribuicao = db.query(Contribuicao).options(
        joinedload(Contribuicao.usuario),
        joinedload(Contribuicao.categoria),
        joinedload(Contribuicao.campanha_evento),
        joinedload(Contribuicao.conta_receber),
    ).filter(Contribuicao.id == contribuicao_id).first()
    
    if not contribuicao:
        raise HTTPException(status_code=404, detail="Contribuição não encontrada")
    
    # Verificar se está aprovada
    if contribuicao.status != StatusContribuicao.APROVADO.value:
        raise HTTPException(status_code=400, detail="Recibo disponível apenas para contribuições aprovadas")
    
    # Verificar permissão: contribuinte vê o próprio; admin/master podem ver qualquer
    tipo_usuario = current_user.tipo_usuario_str.lower() if current_user.tipo_usuario_str else ""
    is_master_recibo = getattr(current_user, "is_master", False) or tipo_usuario == "master"
    if tipo_usuario != "admin" and not is_master_recibo and contribuicao.usuario_id != current_user.id:
        raise HTTPException(status_code=403, detail="Você não tem permissão para acessar este recibo")
    
    # Carregar dados do sindicato
    sindicato = db.query(Sindicato).first()
    if not sindicato:
        raise HTTPException(status_code=404, detail="Dados da empresa não encontrados")
    
    if not contribuicao.usuario:
        raise HTTPException(status_code=404, detail="Dados do contribuinte não encontrados")
    
    ref_tabela = None
    if contribuicao.conta_receber_id:
        ref_tabela = montar_referencia_tabela_conta_receber(
            db,
            contribuicao.conta_receber_id,
            contribuicao.data_pagamento,
        )
    # Gerar recibo
    recibo_buffer = gerar_recibo_contribuicao(
        nome_contribuinte=contribuicao.usuario.nome,
        cpf_contribuinte=contribuicao.usuario.cpf,
        data_contribuicao=contribuicao.data_pagamento,
        valor_contribuicao=contribuicao.valor,
        nome_empresa=sindicato.nome_fantasia or sindicato.razao_social,
        cnpj_empresa=sindicato.cnpj,
        endereco_empresa=sindicato.endereco,
        data_emissao=contribuicao.data_conciliacao.date() if contribuicao.data_conciliacao else None,
        logo_path=sindicato.logomarca_path,
        referencia_tabela_ar=ref_tabela,
    )
    
    nome_arquivo = f"recibo_contribuicao_{contribuicao.id}_{contribuicao.data_pagamento.strftime('%Y%m%d')}.pdf"
    
    def iter_pdf():
        recibo_buffer.seek(0)
        yield recibo_buffer.read()
        recibo_buffer.close()
    
    return StreamingResponse(
        iter_pdf(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"inline; filename={nome_arquivo}"}
    )

