from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.middleware.api_prefix_fix import ApiPrefixFixMiddleware
from app.core.config import settings
from app.core.schema_migrations import ensure_contribuicao_conta_receber_column
from app.api.endpoints import (
    auth, usuarios, sindicato, contribuicoes, dashboard, tipos_usuario,
    recursos, permissoes, livro_caixa, relatorio_contribuicoes,
    relatorio_aniversariantes, classes, categorias, despesas,
    tipos_despesa, campanhas_eventos, contribuicao_publica,
    configuracao_sistema, uploads, logs, relatorio_despesas, contas_receber, atualizacoes
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_contribuicao_conta_receber_column()
    yield


app = FastAPI(
    title="ControlTech ERP API",
    description="API do sistema ERP para gestão de sindicato",
    version="1.0.0",
    lifespan=lifespan,
)

def _build_allowed_origins():
    origins = {
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    }

    frontend_port = settings.FRONTEND_PORT
    domains = [d.strip() for d in settings.APP_DOMAINS.split(",") if d.strip()]
    for domain in domains:
        origins.add(f"http://{domain}")
        origins.add(f"https://{domain}")
        origins.add(f"http://{domain}:{frontend_port}")
        origins.add(f"https://{domain}:{frontend_port}")

    if settings.FRONTEND_URL:
        origins.add(settings.FRONTEND_URL.rstrip("/"))

    extra = [o.strip() for o in settings.EXTRA_CORS_ORIGINS.split(",") if o.strip()]
    origins.update(extra)
    return sorted(origins)


# Configurar CORS
allowed_origins = _build_allowed_origins()

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Depois do CORS: executa primeiro no request — corrige path se o Nginx removeu /api
app.add_middleware(ApiPrefixFixMiddleware)

# Incluir rotas
app.include_router(auth.router, prefix="/api/auth", tags=["Autenticação"])
app.include_router(usuarios.router, prefix="/api/usuarios", tags=["Usuários"])
app.include_router(sindicato.router, prefix="/api/sindicato", tags=["Sindicato"])
app.include_router(contribuicoes.router, prefix="/api/contribuicoes", tags=["Contribuições"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(tipos_usuario.router, prefix="/api/tipos-usuario", tags=["Tipos de Usuário"])
app.include_router(recursos.router, prefix="/api/recursos", tags=["Recursos"])
app.include_router(permissoes.router, prefix="/api/permissoes", tags=["Permissões"])
app.include_router(livro_caixa.router, prefix="/api/livro-caixa", tags=["Livro Caixa"])
app.include_router(relatorio_contribuicoes.router, prefix="/api/relatorios/contribuicoes", tags=["Relatórios"])
app.include_router(relatorio_aniversariantes.router, prefix="/api/relatorios/aniversariantes", tags=["Relatórios"])
app.include_router(relatorio_despesas.router, prefix="/api/relatorios/despesas", tags=["Relatórios"])
app.include_router(classes.router, prefix="/api/classes", tags=["Classes"])
app.include_router(categorias.router, prefix="/api/categorias", tags=["Categorias"])
app.include_router(despesas.router, prefix="/api/despesas", tags=["Despesas"])
app.include_router(tipos_despesa.router, prefix="/api/tipos-despesa", tags=["Tipos de Despesa"])
app.include_router(campanhas_eventos.router, prefix="/api/campanhas-eventos", tags=["Campanhas e Eventos"])
app.include_router(contribuicao_publica.router, prefix="/api/publico", tags=["Público"])
app.include_router(configuracao_sistema.router, prefix="/api/configuracao-sistema", tags=["Configuração"])
app.include_router(uploads.router, prefix="/api/uploads", tags=["Uploads"])
app.include_router(logs.router, prefix="/api/logs", tags=["Logs"])
app.include_router(contas_receber.router, prefix="/api/contas-receber", tags=["Contas a Receber"])
app.include_router(atualizacoes.router, prefix="/api/atualizacoes", tags=["Atualizações"])


@app.get("/")
def root():
    return {"message": "ControlTech ERP API", "version": "1.0.0"}


@app.get("/api/valor-sugerido")
def valor_sugerido():
    """Endpoint simples para testar se a API está funcionando"""
    return {"status": "ok", "message": "API funcionando"}
