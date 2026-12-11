from fastapi import Request
from fastapi.responses import RedirectResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.banco_de_dados.sessao_repositorio import SessaoRepositorio
from app.dependencias import banco_de_dados

# Caminhos que qualquer pessoa pode acessar sem estar logada
ROTAS_PUBLICAS = ("/login", "/registro", "/static", "/health")


async def sessao_valida(token: str) -> bool:
    """Confere no banco se o token pertence a uma sessão existente."""
    usuario_id = await SessaoRepositorio(banco_de_dados).buscar_usuario_id(token)
    return usuario_id is not None


class AuthenticationToken(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith(ROTAS_PUBLICAS):
            return await call_next(request)

        token = request.cookies.get("session_token")

        if not token or not await sessao_valida(token):
            return RedirectResponse(url="/login", status_code=303)

        return await call_next(request)
