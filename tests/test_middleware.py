"""Testes do middleware que protege as rotas privadas."""
from unittest.mock import AsyncMock, patch


def test_rota_privada_sem_cookie_redireciona_para_login(client, cliente_repo):
    resposta = client.get("/api/clientes/")

    assert resposta.status_code == 303
    assert resposta.headers["location"] == "/login"
    # A rota nem chegou a ser executada
    cliente_repo.listar_clientes.assert_not_awaited()


def test_rota_privada_com_token_invalido_redireciona_para_login(client):
    client.cookies.set("session_token", "token-falso")

    with patch("app.autenticacao_middleware.sessao_valida", AsyncMock(return_value=False)) as sessao_valida:
        resposta = client.get("/api/clientes/")

    assert resposta.status_code == 303
    assert resposta.headers["location"] == "/login"
    sessao_valida.assert_awaited_once_with("token-falso")


def test_rota_privada_com_sessao_valida_responde(client_logado, cliente_repo):
    cliente_repo.listar_clientes.return_value = []

    resposta = client_logado.get("/api/clientes/")

    assert resposta.status_code == 200


def test_rotas_publicas_nao_exigem_login(client):
    assert client.get("/health").status_code == 200
    assert client.get("/login/").status_code == 200
    assert client.get("/registro/").status_code == 200
