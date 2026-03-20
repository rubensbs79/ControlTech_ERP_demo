import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = os.getenv('DATABASE_URL', 'mysql+pymysql://root:..Rubens096@localhost/controltech_erp')
    SECRET_KEY: str = os.getenv('SECRET_KEY', 'your-secret-key-here-change-in-production')
    ALGORITHM: str = os.getenv('ALGORITHM', 'HS256')
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', '1440'))
    UPLOAD_DIR: str = os.getenv('UPLOAD_DIR', 'uploads/comprovantes')
    MAX_UPLOAD_SIZE: int = int(os.getenv('MAX_UPLOAD_SIZE', '1048576'))
    # URL do frontend (defina em .env / .runtime.env por ambiente; não fixar domínio de produção no código)
    FRONTEND_URL: str = os.getenv('FRONTEND_URL', 'http://127.0.0.1:8101')
    FRONTEND_PORT: int = int(os.getenv('FRONTEND_PORT', '8101'))
    BACKEND_PORT: int = int(os.getenv('BACKEND_PORT', '8102'))
    # Hostnames permitidos (CORS/Vite): separados por vírgula; vazio = só origens locais já tratadas em main.py
    APP_DOMAINS: str = os.getenv('APP_DOMAINS', 'localhost,127.0.0.1')
    EXTRA_CORS_ORIGINS: str = os.getenv('EXTRA_CORS_ORIGINS', '')

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
