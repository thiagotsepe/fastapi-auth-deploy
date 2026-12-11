from fastapi import APIRouter, Depends, Form
from typing import Annotated

from fastapi.requests import Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.banco_de_dados.usuario_repositorio import UsuarioRepositorio
from app.banco_de_dados.sessao_repositorio import SessaoRepositorio
from app.dependencias import obter_usuario_repositorio, obter_sessao_repositorio

router = APIRouter(
    prefix="/login"
)

templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
async def pagina_login(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@router.post("/")
async def login(
    request: Request,
    usuario_repositorio: Annotated[UsuarioRepositorio, Depends(obter_usuario_repositorio)],
    sessao_repositorio: Annotated[SessaoRepositorio, Depends(obter_sessao_repositorio)],
    email: str = Form(...),
    senha: str = Form(...),
):
    usuario = await usuario_repositorio.autenticar_usuario(email, senha)
    if usuario:
        token = await sessao_repositorio.criar_sessao(usuario.id_)
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie(key="session_token", value=token, httponly=True, samesite="lax")
        return response

    # Em caso de erro, devolvemos só o email: a senha nunca volta para a página
    return templates.TemplateResponse(request=request, name="login.html", context={
        "email": email,
        "error": "Credenciais inválidas"
    })
