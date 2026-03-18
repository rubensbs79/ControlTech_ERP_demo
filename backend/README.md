# ERP Sindicato - Backend

Backend do sistema ERP para gestão de sindicato desenvolvido com FastAPI.

## Requisitos

- Python 3.9+
- MySQL 8.0+
- pip

## Instalação

1. Clone o repositório e entre na pasta do backend:
```bash
cd backend
```

2. Crie um ambiente virtual:
```bash
python -m venv venv
```

3. Ative o ambiente virtual:
- Linux/Mac:
```bash
source venv/bin/activate
```
- Windows:
```bash
venv\Scripts\activate
```

4. Instale as dependências:
```bash
pip install -r requirements.txt
```

5. Configure o arquivo `.env`:
```bash
cp .env.example .env
```

Edite o arquivo `.env` com suas configurações:
```
DATABASE_URL=mysql+pymysql://user:password@localhost/erp_sindicato
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
UPLOAD_DIR=uploads/comprovantes
MAX_UPLOAD_SIZE=1048576
```

6. Configure o banco de dados MySQL:
```bash
mysql -u root -p < scripts/create_database.sql
```

Ou execute o script SQL manualmente no MySQL.

7. Crie as tabelas no banco (se necessário):
```bash
python -c "from app.core.database import engine, Base; from app.models import *; Base.metadata.create_all(bind=engine)"
```

## Executando o servidor

```bash
uvicorn app.main:app --reload
```

O servidor estará disponível em: `http://localhost:8000`

## Documentação da API

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Estrutura do Projeto

```
backend/
├── app/
│   ├── api/
│   │   ├── endpoints/
│   │   │   ├── auth.py
│   │   │   ├── usuarios.py
│   │   │   ├── sindicato.py
│   │   │   ├── contribuicoes.py
│   │   │   ├── dashboard.py
│   │   │   └── categorias.py
│   │   └── deps.py
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── database.py
│   ├── models/
│   │   ├── usuario.py
│   │   ├── sindicato.py
│   │   ├── categoria_contribuicao.py
│   │   └── contribuicao.py
│   ├── schemas/
│   │   ├── usuario.py
│   │   ├── sindicato.py
│   │   ├── contribuicao.py
│   │   ├── auth.py
│   │   └── dashboard.py
│   ├── services/
│   │   ├── auth_service.py
│   │   └── file_service.py
│   └── main.py
├── uploads/
│   └── comprovantes/
├── scripts/
│   └── create_database.sql
├── requirements.txt
└── README.md
```

## Criar usuário admin inicial

Após configurar o banco, você pode criar um usuário admin executando:

```python
from app.core.database import SessionLocal
from app.models.usuario import Usuario, TipoUsuario
from app.core.security import get_password_hash

db = SessionLocal()
admin = Usuario(
    nome="Administrador",
    cpf="00000000000",
    email="admin@example.com",
    telefone="(00) 00000-0000",
    endereco="Endereço",
    senha_hash=get_password_hash("senha123"),
    tipo_usuario=TipoUsuario.ADMIN
)
db.add(admin)
db.commit()
db.close()
```

## Notas

- Os arquivos de comprovante são salvos em `uploads/comprovantes/`
- O token JWT expira em 24 horas por padrão
- Todas as senhas são hash com bcrypt
- Os uploads são limitados a 1MB (PDF ou JPG)






