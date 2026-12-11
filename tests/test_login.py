"""Testes de login e logout."""
from app.modelos.usuario import Usuario


def test_login_com_credenciais_corretas_cria_sessao_e_cookie(client, usuario_repo, sessao_repo):
    usuario_repo.autenticar_usuario.return_value = Usuario(id_=1, nome="Thiago", email="thiago@email.com")
    sessao_repo.criar_sessao.return_value = "token-aleatorio-123"

    resposta = client.post("/login/", data={"email": "thiago@email.com", "senha": "minhasenha"})

    assert resposta.status_code == 303
    assert resposta.headers["location"] == "/"
    cookie = resposta.headers["set-cookie"]
    assert "session_token=token-aleatorio-123" in cookie
    assert "httponly" in cookie.lower()  # o JavaScript da página não consegue ler o cookie
    usuario_repo.autenticar_usuario.assert_awaited_once_with("thiago@email.com", "minhasenha")
    sessao_repo.criar_sessao.assert_awaited_once_with(1)


def test_login_com_credenciais_erradas_mostra_erro(client, usuario_repo, sessao_repo):
    usuario_repo.autenticar_usuario.return_value = None

    resposta = client.post("/login/", data={"email": "thiago@email.com", "senha": "errada"})

    assert resposta.status_code == 200
    assert "Credenciais inválidas" in resposta.text
    assert "set-cookie" not in resposta.headers
    sessao_repo.criar_sessao.assert_not_awaited()


def test_login_com_erro_nao_devolve_a_senha_na_pagina(client, usuario_repo):
    usuario_repo.autenticar_usuario.return_value = None

    resposta = client.post("/login/", data={"email": "thiago@email.com", "senha": "senha-secreta-987"})

    assert "senha-secreta-987" not in resposta.text


def test_logout_apaga_a_sessao_e_o_cookie(client_logado, sessao_repo):
    resposta = client_logado.get("/logout")

    assert resposta.status_code == 303
    assert resposta.headers["location"] == "/login"
    sessao_repo.deletar_sessao.assert_awaited_once_with("token-de-teste")
    assert 'session_token=""' in resposta.headers["set-cookie"]
