import os
import uuid
from pathlib import Path
from fastapi import UploadFile, HTTPException, status
from app.core.config import settings


ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg"}
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "image/jpeg",
    "image/jpg"
}


def validate_file(file: UploadFile) -> None:
    """Valida tipo e tamanho do arquivo"""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Nome do arquivo não fornecido"
        )
    
    # Validar extensão
    file_extension = Path(file.filename).suffix.lower()
    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tipo de arquivo não permitido. Permitidos: PDF, JPG"
        )
    
    # Validar MIME type (pode ser None em alguns casos)
    if file.content_type and file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tipo MIME não permitido"
        )
    
    # Validar tamanho (será verificado ao salvar)


async def save_upload_file(file: UploadFile, user_id: int) -> tuple[str, str]:
    """Salva arquivo de upload e retorna (path, nome_original)"""
    validate_file(file)
    
    # Ler conteúdo do arquivo
    contents = await file.read()
    
    # Validar tamanho
    if len(contents) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Arquivo muito grande. Tamanho máximo: {settings.MAX_UPLOAD_SIZE / 1024 / 1024:.1f}MB"
        )
    
    # Gerar nome único para o arquivo
    file_extension = Path(file.filename).suffix.lower()
    unique_filename = f"{user_id}_{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
    
    # Garantir que o diretório existe
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    # Salvar arquivo
    with open(file_path, "wb") as f:
        f.write(contents)
    
    # Retornar path relativo para servir via /api/uploads
    # Guardamos apenas o nome do arquivo, o endpoint API vai buscar no diretório
    relative_path = f"/api/uploads/{unique_filename}"
    return relative_path, file.filename


def delete_file(file_path: str) -> None:
    """Deleta arquivo do servidor"""
    if not file_path:
        return
        
    # Se for path relativo (/uploads/...), converter para absoluto
    if file_path.startswith("/uploads/"):
        filename = os.path.basename(file_path)
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
    
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception as e:
            print(f"Erro ao deletar arquivo {file_path}: {e}")

