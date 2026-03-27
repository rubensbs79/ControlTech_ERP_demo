import os
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings

# Pasta backend/ (app/, uploads/, etc.) — evita UPLOAD_DIR relativo ao CWD do processo (systemd/Docker).
BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent


def _normalize_upload_dir(v: str) -> str:
    """Caminho absoluto para uploads; relativo é resolvido a partir de backend/."""
    raw = (v or "").strip() or "uploads/comprovantes"
    p = Path(raw)
    if p.is_absolute():
        return str(p.resolve())
    return str((BACKEND_ROOT / raw).resolve())


class Settings(BaseSettings):
    DATABASE_URL: str = os.getenv('DATABASE_URL', 'mysql+pymysql://root:..Rubens096@localhost/controltech_erp')
    SECRET_KEY: str = os.getenv('SECRET_KEY', 'your-secret-key-here-change-in-production')
    ALGORITHM: str = os.getenv('ALGORITHM', 'HS256')
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', '1440'))
    UPLOAD_DIR: str = "uploads/comprovantes"
    MAX_UPLOAD_SIZE: int = int(os.getenv('MAX_UPLOAD_SIZE', '1048576'))
    # URL do frontend e portas: demo 8101/8102; produção 8001/8002 — sobrescreva via .env / .runtime.env
    FRONTEND_URL: str = os.getenv('FRONTEND_URL', 'http://127.0.0.1:8101')
    FRONTEND_PORT: int = int(os.getenv('FRONTEND_PORT', '8101'))
    BACKEND_PORT: int = int(os.getenv('BACKEND_PORT', '8102'))
    # Hostnames permitidos (CORS/Vite): separados por vírgula; vazio = só origens locais já tratadas em main.py
    APP_DOMAINS: str = os.getenv('APP_DOMAINS', 'localhost,127.0.0.1')
    EXTRA_CORS_ORIGINS: str = os.getenv('EXTRA_CORS_ORIGINS', '')
    # Tela "Atualizações" (master): caminhos para manifest, estado de prod e comandos copiáveis
    DEMO_APP_ROOT: str = os.getenv('DEMO_APP_ROOT', '/opt/ControlTech_ERP_demo')
    PRODUCTION_APP_ROOT: str = os.getenv('PRODUCTION_APP_ROOT', '/opt/ControlTech_ERP')

    @field_validator("UPLOAD_DIR", mode="after")
    @classmethod
    def upload_dir_absoluto(cls, v: str) -> str:
        return _normalize_upload_dir(v)

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
