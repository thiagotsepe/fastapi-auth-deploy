from typing import Annotated

from fastapi import APIRouter, Depends, Form
from fastapi.requests import Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.banco_de_dados.usuario_repositorio import UsuarioRepositorio, UsuarioCriarAtualizar
from app.dependencias import obter_usuario_repositorio

router = APIRouter(
    prefix="/registro"
)

templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
async def pagina_registro(request: Request):
    return templates.TemplateResponse(request=request, name="registro.html")

def pagina_com_erro(request: Request, erro: str, nome: str, email: str):
    # Devolvemos nome e email para o usuário não precisar digitar de novo.
    # As senhas nunca voltam para a página.
    return templates.TemplateResponse(request=request, name="registro.html", context={
        "error": erro,
        "nome": nome,
        "email": email,
    })

@router.post("/")
async def registrar_usuario(
    request: Request,
    usuario_repositorio: Annotated[UsuarioRepositorio, Depends(obter_usuario_repositorio)],
    nome: str = Form(...),
    email: str = Form(...),
    senha: str = Form(...),
    confirma_senha: str = Form(...),
):
    if not all([email, senha, nome, confirma_senha]):
        return pagina_com_erro(request, "Campos obrigatórios faltantes", nome, email)

    if senha != confirma_senha:
        return pagina_com_erro(request, "As senhas não conferem", nome, email)

    usuario_existente = await usuario_repositorio.buscar_usuario_por_email(email)
    if usuario_existente:
        return pagina_com_erro(request, "Usuário inválido", nome, email)

    usuario_criar = UsuarioCriarAtualizar(nome=nome, email=email, senha=senha)
    usuario = await usuario_repositorio.criar_usuario(usuario_criar)

    if usuario:
        return RedirectResponse(url="/login", status_code=303)

    return pagina_com_erro(request, "Não foi possível criar o usuário, tente novamente mais tarde", nome, email)
