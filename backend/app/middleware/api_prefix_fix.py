"""
Recompõe o prefixo /api quando o proxy (ex.: Nginx com proxy_pass ...8202/)
remove o segmento /api e o ASGI recebe /auth/login em vez de /api/auth/login.

Sem isso, o cliente chama corretamente https://domínio/api/... mas o backend
registra 404 porque o path visto pelo FastAPI perdeu /api.
"""


class ApiPrefixFixMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")

        if path.startswith("/api/") or path == "/api":
            await self.app(scope, receive, send)
            return

        # Raiz e documentação OpenAPI
        if path in ("/", "/openapi.json", "/docs", "/redoc", "/favicon.ico"):
            await self.app(scope, receive, send)
            return
        if path.startswith("/docs") or path.startswith("/openapi"):
            await self.app(scope, receive, send)
            return

        scope = dict(scope)
        scope["path"] = "/api" + path if path.startswith("/") else "/api/" + path
        scope["raw_path"] = scope["path"].encode("utf-8")
        await self.app(scope, receive, send)
