"""
Configurações compartilhadas pelos testes (fixtures).

Ideia principal: nos testes das rotas, trocamos os repositórios de verdade
(que falam com o SQLite) por objetos falsos do tipo AsyncMock. Assim testamos
só a lógica das rotas, sem depender do banco de dados.
"""
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.dependencias import (
    obter_cliente_repositorio,
    obter_usuario_repositorio,
    obter_sessao_repositorio,
)


@pytest.fixture
def cliente_repo():
    # AsyncMock: um objeto falso cujos métodos podem ser chamados com "await"
    return AsyncMock()


@pytest.fixture
def usuario_repo():
    return AsyncMock()


@pytest.fixture
def sessao_repo():
    return AsyncMock()


@pytest.fixture
def client(cliente_repo, usuario_repo, sessao_repo):
    # dependency_overrides: quando uma rota pedir o repositório de verdade,
    # o FastAPI entrega o nosso mock no lugar
    app.dependency_overrides[obter_cliente_repositorio] = lambda: cliente_repo
    app.dependency_overrides[obter_usuario_repositorio] = lambda: usuario_repo
    app.dependency_overrides[obter_sessao_repositorio] = lambda: sessao_repo

    # follow_redirects=False: queremos ver o redirecionamento (303), não segui-lo
    with TestClient(app, follow_redirects=False) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def client_logado(client):
    # O middleware chama sessao_valida() para conferir o cookie.
    # Aqui trocamos essa função por um AsyncMock que sempre responde True,
    # simulando um usuário com sessão válida.
    with patch("app.autenticacao_middleware.sessao_valida", AsyncMock(return_value=True)):
        client.cookies.set("session_token", "token-de-teste")
        yield client
