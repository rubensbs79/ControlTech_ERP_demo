import os
import uuid
from pathlib import Path
from fastapi import UploadFile, HTTPException, status
from app.core.config import settings


ALLOWED_LOGO_EXTENSIONS = {".jpg", ".jpeg"}
ALLOWED_LOGO_MIME_TYPES = {
    "image/jpeg",
    "image/jpg"
}
MAX_LOGO_SIZE = 2 * 1024 * 1024  # 2MB


def validate_logo_file(file: UploadFile) -> None:
    """Valida tipo e tamanho do arquivo de logomarca (apenas JPG)"""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Nome do arquivo não fornecido"
        )
    
    # Validar extensão (apenas JPG)
    file_extension = Path(file.filename).suffix.lower()
    if file_extension not in ALLOWED_LOGO_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tipo de arquivo não permitido. Apenas arquivos JPG são aceitos para logomarca."
        )
    
    # Validar MIME type
    if file.content_type and file.content_type not in ALLOWED_LOGO_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tipo MIME não permitido. Apenas imagens JPG são aceitas."
        )


async def save_logo_file(file: UploadFile, tipo: str = "header") -> str:
    """Salva arquivo de logomarca e retorna o path relativo
    
    Args:
        file: Arquivo de upload
        tipo: Tipo de logomarca ("header", "sidebar" ou "login")
    """
    validate_logo_file(file)
    
    # Ler conteúdo do arquivo
    contents = await file.read()
    
    # Validar tamanho (2MB para logomarca)
    if len(contents) > MAX_LOGO_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Arquivo muito grande. Tamanho máximo: {MAX_LOGO_SIZE / 1024 / 1024:.1f}MB"
        )
    
    # Criar diretório para logomarcas se não existir
    logo_dir = os.path.join(settings.UPLOAD_DIR, "logos")
    os.makedirs(logo_dir, exist_ok=True)
    
    # Gerar nome único para o arquivo baseado no tipo
    file_extension = Path(file.filename).suffix.lower()
    if tipo == "sidebar":
        prefix = "logo_sidebar_"
    elif tipo == "login":
        prefix = "logo_login_"
    else:
        prefix = "logo_"
    unique_filename = f"{prefix}{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(logo_dir, unique_filename)
    
    # Salvar arquivo
    with open(file_path, "wb") as f:
        f.write(contents)
    
    # Retornar path relativo para servir via /api/uploads/logos
    relative_path = f"/api/uploads/logos/{unique_filename}"
    return relative_path


def delete_logo_file(logo_path: str) -> None:
    """Deleta arquivo de logomarca do servidor"""
    if not logo_path:
        return
    
    # Se for path relativo (/api/uploads/logos/... ou /uploads/logos/...), converter para absoluto
    if logo_path.startswith("/api/uploads/logos/"):
        filename = os.path.basename(logo_path)
        file_path = os.path.join(settings.UPLOAD_DIR, "logos", filename)
    elif logo_path.startswith("/uploads/logos/"):
        filename = os.path.basename(logo_path)
        file_path = os.path.join(settings.UPLOAD_DIR, "logos", filename)
    else:
        file_path = logo_path
    
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception as e:
            print(f"Erro ao deletar logomarca {file_path}: {e}")


