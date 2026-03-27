from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
import os
from pathlib import Path
from app.core.config import settings
from app.api.deps import get_optional_current_user
from app.models.usuario import Usuario

router = APIRouter()


@router.get("/{filename:path}")
async def servir_comprovante(
    filename: str,
    current_user: Optional[Usuario] = Depends(get_optional_current_user),
):
    """
    Serve arquivos de comprovante (PDF/JPG).
    Aceita filename direto ou path completo (/uploads/filename.ext)
    """
    # Extrair apenas o nome do arquivo do path
    # Pode vir em vários formatos: /api/uploads/filename.pdf, /uploads/filename.pdf, uploads/comprovantes/filename.pdf, ou apenas filename.pdf
    safe_filename = filename
    
    # Remover prefixos comuns
    if safe_filename.startswith('/api/uploads/'):
        safe_filename = safe_filename.replace('/api/uploads/', '')
        # Remover subdiretórios se existirem
        if safe_filename.startswith('logos/'):
            safe_filename = safe_filename.replace('logos/', '')
        elif safe_filename.startswith('comprovantes/'):
            safe_filename = safe_filename.replace('comprovantes/', '')
    elif safe_filename.startswith('/uploads/'):
        safe_filename = safe_filename.replace('/uploads/', '')
        # Se ainda tem comprovantes/ ou logos/ no meio, remover também
        if safe_filename.startswith('comprovantes/'):
            safe_filename = safe_filename.replace('comprovantes/', '')
        elif safe_filename.startswith('logos/'):
            safe_filename = safe_filename.replace('logos/', '')
    elif safe_filename.startswith('uploads/'):
        safe_filename = safe_filename.replace('uploads/', '')
        if safe_filename.startswith('comprovantes/'):
            safe_filename = safe_filename.replace('comprovantes/', '')
        elif safe_filename.startswith('logos/'):
            safe_filename = safe_filename.replace('logos/', '')
    
    # Pegar apenas o nome do arquivo (última parte após /)
    safe_filename = os.path.basename(safe_filename)
    
    # Limpar espaços
    safe_filename = safe_filename.strip()
    
    # Prevenir path traversal
    if ".." in safe_filename or "/" in safe_filename or "\\" in safe_filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Nome de arquivo inválido"
        )
    
    # Verificar se é uma requisição para logomarca (logo_xxx ou logo_sidebar_xxx)
    is_logo = safe_filename.startswith("logo_")

    # Comprovantes exigem sessão; logomarcas podem ser lidas sem Bearer (ex.: <img src> em telas de preview)
    if not is_logo and current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não autenticado",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Lista de diretórios para procurar
    search_dirs = []
    
    if is_logo:
        # Para logomarcas (header ou sidebar), procurar no diretório logos
        logo_dir = os.path.join(settings.UPLOAD_DIR, "logos")
        search_dirs.append(logo_dir)
    else:
        # Para comprovantes, procurar no diretório principal e antigo
        search_dirs.append(settings.UPLOAD_DIR)
        
        # Adicionar diretório antigo se diferente
        backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        old_upload_dir = os.path.join(backend_dir, "uploads", "comprovantes")
        if old_upload_dir not in search_dirs and os.path.exists(old_upload_dir):
            search_dirs.append(old_upload_dir)
    
    # Procurar o arquivo nos diretórios
    file_full_path = None
    for search_dir in search_dirs:
        candidate_path = os.path.join(search_dir, safe_filename)
        if os.path.exists(candidate_path) and os.path.isfile(candidate_path):
            file_full_path = candidate_path
            break
    
    # Se não encontrou em nenhum lugar
    if not file_full_path:
        # Log detalhado para debug
        print(f"[DEBUG] Arquivo não encontrado:")
        print(f"  - Filename recebido: {filename}")
        print(f"  - Safe filename extraído: {safe_filename}")
        print(f"  - Diretórios pesquisados:")
        for d in search_dirs:
            exists = os.path.exists(d)
            count = len([f for f in os.listdir(d) if os.path.isfile(os.path.join(d, f))]) if exists else 0
            print(f"    - {d} (existe: {exists}, arquivos: {count})")
        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Arquivo não encontrado: {safe_filename}"
        )
    
    # Verificar se é um arquivo permitido
    file_extension = Path(safe_filename).suffix.lower()
    if file_extension not in [".pdf", ".jpg", ".jpeg"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tipo de arquivo não permitido"
        )
    
    # Determinar media type
    media_type_map = {
        ".pdf": "application/pdf",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg"
    }
    media_type = media_type_map.get(file_extension, "application/octet-stream")
    
    return FileResponse(
        path=file_full_path,
        media_type=media_type,
        filename=safe_filename
    )
