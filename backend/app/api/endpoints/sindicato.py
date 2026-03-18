from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.schemas.empresa import EmpresaCreate, EmpresaUpdate, EmpresaResponse
from app.api.deps import get_current_active_admin, get_current_master_user, get_optional_current_user
from app.models.sindicato import Sindicato
from app.models.usuario import Usuario
from app.services.logo_service import save_logo_file, delete_logo_file

router = APIRouter()


@router.get("/logo-sidebar/{empresa_id}")
def obter_logo_sidebar(
    empresa_id: int,
    db: Session = Depends(get_db)
):
    """Obter logo do sidebar da empresa (público - não requer autenticação)"""
    from fastapi.responses import FileResponse
    import os
    from app.core.config import settings
    
    sindicato = db.query(Sindicato).filter(Sindicato.id == empresa_id).first()
    if not sindicato:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Empresa com ID {empresa_id} não encontrada"
        )
    
    if not sindicato.logomarca_sidebar_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Logo do sidebar não configurada para esta empresa"
        )
    
    # Extrair nome do arquivo do path
    logo_path = sindicato.logomarca_sidebar_path
    print(f"[DEBUG] Logo path do banco: {logo_path}")
    
    # Remover /api/uploads/logos/ se presente
    if logo_path.startswith("/api/uploads/logos/"):
        filename = logo_path.replace("/api/uploads/logos/", "")
    elif logo_path.startswith("/uploads/logos/"):
        filename = logo_path.replace("/uploads/logos/", "")
    elif logo_path.startswith("uploads/logos/"):
        filename = logo_path.replace("uploads/logos/", "")
    else:
        filename = os.path.basename(logo_path)
    
    print(f"[DEBUG] Filename extraído: {filename}")
    
    # Construir caminho completo do arquivo
    logo_dir = os.path.join(settings.UPLOAD_DIR, "logos")
    file_path = os.path.join(logo_dir, filename)
    
    print(f"[DEBUG] Caminho completo do arquivo: {file_path}")
    print(f"[DEBUG] Arquivo existe: {os.path.exists(file_path)}")
    
    # Verificar se arquivo existe
    if not os.path.exists(file_path) or not os.path.isfile(file_path):
        # Tentar buscar apenas pelo nome do arquivo se o path completo não funcionar
        if "/" in filename or "\\" in filename:
            filename = os.path.basename(filename)
            file_path = os.path.join(logo_dir, filename)
            print(f"[DEBUG] Tentando com apenas o nome: {file_path}")
        
        if not os.path.exists(file_path) or not os.path.isfile(file_path):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Arquivo da logo não encontrado: {file_path}"
            )
    
    # Retornar arquivo
    return FileResponse(
        file_path,
        media_type="image/jpeg",
        filename=filename
    )


@router.get("", response_model=EmpresaResponse)
def obter_sindicato(
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    db: Session = Depends(get_db),
    current_user: Optional[Usuario] = Depends(get_optional_current_user)
):
    """Obter dados da empresa (acessível para todos, mas filtra por empresa se autenticado)"""
    # Se não houver usuário autenticado, retornar primeira empresa (compatibilidade)
    if not current_user:
        if empresa_id:
            sindicato = db.query(Sindicato).filter(Sindicato.id == empresa_id).first()
        else:
            sindicato = db.query(Sindicato).first()
        if not sindicato:
            raise HTTPException(status_code=404, detail="Dados da empresa não cadastrados")
        return sindicato
    
    # Se for master, pode especificar empresa_id, senão usa a empresa do usuário
    is_master = getattr(current_user, 'is_master', False) or current_user.tipo_usuario_str == "master"
    
    if is_master:
        # Master pode especificar empresa_id ou ver a primeira
        if empresa_id:
            sindicato = db.query(Sindicato).filter(Sindicato.id == empresa_id).first()
        else:
            # Master sem empresa_id específica retorna a primeira
            sindicato = db.query(Sindicato).order_by(Sindicato.id).first()
    else:
        # Usuário normal usa sua empresa
        empresa_id_user = getattr(current_user, 'empresa_id', None)
        if empresa_id_user:
            sindicato = db.query(Sindicato).filter(Sindicato.id == empresa_id_user).first()
        else:
            # Fallback para primeira empresa (compatibilidade)
            sindicato = db.query(Sindicato).order_by(Sindicato.id).first()
    
    if not sindicato:
        raise HTTPException(status_code=404, detail="Dados da empresa não cadastrados")
    return sindicato


@router.post("", response_model=EmpresaResponse, status_code=status.HTTP_201_CREATED)
def criar_empresa(
    empresa_data: EmpresaCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_master_user)
):
    """Criar nova empresa (Apenas Master)"""
    # Verificar se CNPJ já existe
    cnpj_limpo = ''.join(filter(str.isdigit, empresa_data.cnpj))
    existing = db.query(Sindicato).filter(Sindicato.cnpj == cnpj_limpo).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CNPJ já cadastrado"
        )
    
    # Criar nova empresa
    try:
        from decimal import Decimal
        
        nova_empresa = Sindicato(
            razao_social=empresa_data.razao_social,
            nome_fantasia=empresa_data.nome_fantasia,
            cnpj=cnpj_limpo,
            endereco=empresa_data.endereco,
            email=empresa_data.email,
            telefone=empresa_data.telefone,
            valor_contribuicao_sugerido=Decimal(str(empresa_data.valor_contribuicao_sugerido)),
            nome_menu_sindicato=empresa_data.nome_menu_sindicato or "Sindicato",
            nome_sistema=empresa_data.nome_sistema or "ERP Sindicato",
            email_smtp=empresa_data.email_smtp,
            senha_smtp=empresa_data.senha_smtp,
            servidor_smtp=empresa_data.servidor_smtp,
            porta_smtp=empresa_data.porta_smtp,
            usar_tls=empresa_data.usar_tls if empresa_data.usar_tls is not None else True,
            logomarca_path=empresa_data.logomarca_path,
            logomarca_sidebar_path=empresa_data.logomarca_sidebar_path,
            nome_desenvolvedor=empresa_data.nome_desenvolvedor,
            email_contato=empresa_data.email_contato,
            telefone_contato=empresa_data.telefone_contato
        )
        
        db.add(nova_empresa)
        db.flush()  # Para obter o ID
        
        # Criar campanha padrão para a nova empresa
        from app.models.campanha_evento import CampanhaEvento, StatusCampanha
        from datetime import date
        
        campanha_padrao = CampanhaEvento(
            nome="Campanha Padrão",
            descricao="Campanha padrão para contribuições gerais e históricas",
            data_inicio=date(2000, 1, 1),
            data_fim=None,
            status=StatusCampanha.ATIVA.value,
            empresa_id=nova_empresa.id,
            is_padrao=True
        )
        
        db.add(campanha_padrao)
        db.commit()
        db.refresh(nova_empresa)
        
        return nova_empresa
    except Exception as e:
        db.rollback()
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar empresa: {str(e)}"
        )


@router.get("/listar", response_model=list[EmpresaResponse])
def listar_empresas(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_master_user)
):
    """Listar todas as empresas (Apenas Master)"""
    empresas = db.query(Sindicato).all()
    return empresas


@router.get("/publico", response_model=list[EmpresaResponse])
def listar_empresas_publico(
    db: Session = Depends(get_db)
):
    """Listar todas as empresas (endpoint público para cadastro)"""
    empresas = db.query(Sindicato).order_by(Sindicato.nome_fantasia).all()
    return empresas


@router.put("", response_model=EmpresaResponse)
def atualizar_sindicato(
    sindicato_data: EmpresaUpdate,
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Atualizar dados da empresa (Admin apenas)"""
    # Determinar qual empresa atualizar
    is_master = getattr(current_user, 'is_master', False) or current_user.tipo_usuario_str == "master"
    
    if is_master and empresa_id:
        # Master pode especificar empresa_id
        target_empresa_id = empresa_id
    elif not is_master:
        # Admin normal usa sua própria empresa
        target_empresa_id = getattr(current_user, 'empresa_id', None)
        if not target_empresa_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Usuário não está associado a nenhuma empresa"
            )
    else:
        # Master sem empresa_id específica - erro (não usar .first())
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Master deve especificar empresa_id para atualizar"
        )
    
    sindicato = db.query(Sindicato).filter(Sindicato.id == target_empresa_id).first()
    
    if not sindicato:
        # Se não existe, criar com dados fornecidos
        if isinstance(sindicato_data, EmpresaUpdate):
            # Converter Update para Create se necessário
            create_data = sindicato_data.dict(exclude_unset=True)
            if not all(key in create_data for key in ["razao_social", "nome_fantasia", "cnpj", "endereco", "email", "telefone"]):
                raise HTTPException(status_code=400, detail="Todos os campos obrigatórios devem ser fornecidos para criar a empresa")
            
            sindicato = Sindicato(**create_data)
            db.add(sindicato)
        else:
            sindicato = Sindicato(**sindicato_data.dict())
            db.add(sindicato)
    else:
        # Atualizar dados existentes
        try:
            update_data = sindicato_data.dict(exclude_unset=True)
            
            # Verificar CNPJ único
            if "cnpj" in update_data and update_data["cnpj"] != sindicato.cnpj:
                if db.query(Sindicato).filter(Sindicato.cnpj == update_data["cnpj"]).first():
                    raise HTTPException(status_code=400, detail="CNPJ já cadastrado")
            
            # Converter valor_contribuicao_sugerido para Decimal se presente
            if "valor_contribuicao_sugerido" in update_data:
                from decimal import Decimal
                if update_data["valor_contribuicao_sugerido"] is not None:
                    update_data["valor_contribuicao_sugerido"] = Decimal(str(update_data["valor_contribuicao_sugerido"]))
            
            for key, value in update_data.items():
                setattr(sindicato, key, value)
        except Exception as e:
            db.rollback()
            import traceback
            traceback.print_exc()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao atualizar dados da empresa: {str(e)}"
            )
    
    try:
        db.commit()
        db.refresh(sindicato)
    except Exception as e:
        db.rollback()
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao salvar dados no banco: {str(e)}"
        )
    
    return sindicato


@router.put("/valor-sugerido", response_model=EmpresaResponse)
def atualizar_valor_sugerido(
    valor: float,
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Atualizar valor sugerido de contribuição (Admin apenas)"""
    from decimal import Decimal
    
    if valor < 0:
        raise HTTPException(status_code=400, detail="Valor deve ser positivo")
    
    # Determinar qual empresa atualizar
    is_master = getattr(current_user, 'is_master', False) or current_user.tipo_usuario_str == "master"
    
    if is_master and empresa_id:
        target_empresa_id = empresa_id
    elif not is_master:
        target_empresa_id = getattr(current_user, 'empresa_id', None)
        if not target_empresa_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Usuário não está associado a nenhuma empresa"
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Master deve especificar empresa_id para atualizar"
        )
    
    sindicato = db.query(Sindicato).filter(Sindicato.id == target_empresa_id).first()
    if not sindicato:
        raise HTTPException(status_code=404, detail="Dados da empresa não cadastrados")
    
    sindicato.valor_contribuicao_sugerido = Decimal(str(valor))
    db.commit()
    db.refresh(sindicato)
    
    return sindicato


@router.post("/upload-logo", response_model=EmpresaResponse)
async def upload_logo(
    logomarca: UploadFile = File(...),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Upload de logomarca da empresa (Admin apenas, apenas JPG)"""
    # Determinar qual empresa atualizar
    is_master = getattr(current_user, 'is_master', False) or current_user.tipo_usuario_str == "master"
    
    if is_master and empresa_id:
        target_empresa_id = empresa_id
    elif not is_master:
        target_empresa_id = getattr(current_user, 'empresa_id', None)
        if not target_empresa_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Usuário não está associado a nenhuma empresa"
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Master deve especificar empresa_id para atualizar"
        )
    
    sindicato = db.query(Sindicato).filter(Sindicato.id == target_empresa_id).first()
    if not sindicato:
        raise HTTPException(status_code=404, detail="Dados da empresa não cadastrados")
    
    try:
        # Deletar logomarca antiga se existir
        if sindicato.logomarca_path:
            delete_logo_file(sindicato.logomarca_path)
        
        # Salvar nova logomarca
        logo_path = await save_logo_file(logomarca, tipo="header")
        
        # Atualizar no banco
        sindicato.logomarca_path = logo_path
        db.commit()
        db.refresh(sindicato)
        
        return sindicato
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao fazer upload da logomarca: {str(e)}"
        )


@router.post("/upload-logo-sidebar", response_model=EmpresaResponse)
async def upload_logo_sidebar(
    logomarca: UploadFile = File(...),
    empresa_id: Optional[int] = Query(None, description="ID da empresa (apenas para master)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_active_admin)
):
    """Upload de logomarca da empresa para sidebar (Admin apenas, apenas JPG)"""
    # Determinar qual empresa atualizar
    is_master = getattr(current_user, 'is_master', False) or current_user.tipo_usuario_str == "master"
    
    if is_master and empresa_id:
        target_empresa_id = empresa_id
    elif not is_master:
        target_empresa_id = getattr(current_user, 'empresa_id', None)
        if not target_empresa_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Usuário não está associado a nenhuma empresa"
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Master deve especificar empresa_id para atualizar"
        )
    
    sindicato = db.query(Sindicato).filter(Sindicato.id == target_empresa_id).first()
    if not sindicato:
        raise HTTPException(status_code=404, detail="Dados da empresa não cadastrados")
    
    try:
        # Deletar logomarca antiga se existir
        if sindicato.logomarca_sidebar_path:
            delete_logo_file(sindicato.logomarca_sidebar_path)
        
        # Salvar nova logomarca do sidebar
        logo_path = await save_logo_file(logomarca, tipo="sidebar")
        
        # Atualizar no banco
        sindicato.logomarca_sidebar_path = logo_path
        db.commit()
        db.refresh(sindicato)
        
        return sindicato
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao fazer upload da logomarca do sidebar: {str(e)}"
        )

