import base64
import mimetypes

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import FileResponse, Response
from sqlalchemy.orm import Session
import os
from app.core.database import get_db
from app.core.config import settings
from app.schemas.configuracao_sistema import (
    ConfiguracaoSistemaUpdate,
    ConfiguracaoSistemaResponse
)
from app.api.deps import get_current_master_user, get_optional_current_user
from app.models.configuracao_sistema import ConfiguracaoSistema
from app.models.usuario import Usuario
from app.services.logo_service import save_logo_file, delete_logo_file

router = APIRouter()

# PNG 1x1 transparente — evita 404 no <img> quando não há logo ou arquivo sumiu do disco
_TRANSPARENT_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


def _response_logo_ausente() -> Response:
    return Response(
        content=_TRANSPARENT_PNG,
        media_type="image/png",
        headers={"Cache-Control": "no-store"},
    )


def obter_ou_criar_configuracao(db: Session) -> ConfiguracaoSistema:
    """Obtém ou cria o registro de configuração do sistema (sempre id=1)"""
    config = db.query(ConfiguracaoSistema).filter(ConfiguracaoSistema.id == 1).first()
    if not config:
        config = ConfiguracaoSistema(
            id=1,
            titulo_sistema='ERP Sindicato',
            tempo_sessao_minutos=5
        )
        db.add(config)
        db.commit()
        db.refresh(config)
    return config


@router.get("", response_model=ConfiguracaoSistemaResponse)
def obter_configuracao_sistema(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_optional_current_user)
):
    """Obter configurações globais do sistema (público - usado na tela de login)"""
    config = obter_ou_criar_configuracao(db)
    return config


@router.put("", response_model=ConfiguracaoSistemaResponse)
def atualizar_configuracao_sistema(
    config_data: ConfiguracaoSistemaUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_master_user)
):
    """Atualizar configurações globais do sistema (Apenas Master)"""
    config = obter_ou_criar_configuracao(db)
    
    # Atualizar apenas campos fornecidos
    if config_data.titulo_sistema is not None:
        config.titulo_sistema = config_data.titulo_sistema
    
    if config_data.tempo_sessao_minutos is not None:
        config.tempo_sessao_minutos = config_data.tempo_sessao_minutos
    
    # logomarca_login_path é atualizado apenas via endpoint de upload
    
    try:
        db.commit()
        db.refresh(config)
        return config
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao atualizar configuração: {str(e)}"
        )


@router.post("/upload-logo-login", response_model=ConfiguracaoSistemaResponse)
async def upload_logo_login(
    logomarca: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_master_user)
):
    """Upload de logomarca para tela de login (Apenas Master, apenas JPG)"""
    config = obter_ou_criar_configuracao(db)
    
    try:
        # Deletar logomarca antiga se existir
        if config.logomarca_login_path:
            delete_logo_file(config.logomarca_login_path)
        
        # Salvar nova logomarca
        logo_path = await save_logo_file(logomarca, tipo="login")
        
        # Atualizar no banco
        config.logomarca_login_path = logo_path
        db.commit()
        db.refresh(config)
        
        return config
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao fazer upload da logomarca: {str(e)}"
        )


@router.get("/logo-login")
def obter_logo_login(
    db: Session = Depends(get_db)
):
    """Obter logo do login (público - não requer autenticação). Sem arquivo: PNG 1x1 transparente (200)."""
    config = obter_ou_criar_configuracao(db)
    
    if not config.logomarca_login_path:
        return _response_logo_ausente()
    
    # Extrair nome do arquivo do path
    # Path pode ser: /api/uploads/logos/logo_login_xxx.jpg
    logo_path = config.logomarca_login_path
    
    # Remover /api/uploads/logos/ se presente
    if logo_path.startswith("/api/uploads/logos/"):
        filename = logo_path.replace("/api/uploads/logos/", "")
    elif logo_path.startswith("/uploads/logos/"):
        filename = logo_path.replace("/uploads/logos/", "")
    elif logo_path.startswith("uploads/logos/"):
        filename = logo_path.replace("uploads/logos/", "")
    else:
        filename = os.path.basename(logo_path)
    
    # Construir caminho completo do arquivo
    # UPLOAD_DIR pode ser 'uploads/comprovantes', então precisamos subir um nível para 'uploads/logos'
    # __file__ está em app/api/endpoints/configuracao_sistema.py, precisamos subir 4 níveis para chegar ao backend
    backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    
    # Mesmo diretório que logo_service.save_logo_file: UPLOAD_DIR + "/logos"
    # (ex.: uploads/comprovantes/logos — NÃO usar dirname(uploads/comprovantes), senão o arquivo nunca é encontrado)
    if not os.path.isabs(settings.UPLOAD_DIR):
        upload_dir_abs = os.path.join(backend_dir, settings.UPLOAD_DIR)
    else:
        upload_dir_abs = settings.UPLOAD_DIR

    logo_dir = os.path.join(upload_dir_abs, "logos")
    file_path = os.path.join(logo_dir, filename)
    
    # Verificar se arquivo existe
    if not os.path.exists(file_path) or not os.path.isfile(file_path):
        return _response_logo_ausente()
    
    guessed, _ = mimetypes.guess_type(filename)
    media_type = guessed or "image/jpeg"

    return FileResponse(
        file_path,
        media_type=media_type,
        filename=filename,
    )

