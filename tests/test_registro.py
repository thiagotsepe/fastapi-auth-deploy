"""Testes do cadastro de usuários."""
from app.modelos.usuario import Usuario

DADOS = {
    "nome": "Thiago",
    "email": "thiago@email.com",
    "senha": "senha123",
    "confirma_senha": "senha123",
}


def test_registro_com_senhas_diferentes_nao_cria_usuario(client, usuario_repo):
    # Esse era o bug: antes, o usuário era criado mesmo com senhas diferentes
    resposta = client.post("/registro/", data={**DADOS, "confirma_senha": "outra-senha"})

    assert resposta.status_code == 200
    assert "As senhas não conferem" in resposta.text
    usuario_repo.criar_usuario.assert_not_awaited()


def test_registro_com_email_ja_usado_mostra_erro(client, usuario_repo):
    usuario_repo.buscar_usuario_por_email.return_value = Usuario(id_=1, nome="Outro", email="thiago@email.com")

    resposta = client.post("/registro/", data=DADOS)

    assert "Usuário inválido" in resposta.text
    usuario_repo.criar_usuario.assert_not_awaited()


def test_registro_valido_cria_usuario_e_redireciona(client, usuario_repo):
    usuario_repo.buscar_usuario_por_email.return_value = None
    usuario_repo.criar_usuario.return_value = Usuario(id_=2, nome="Thiago", email="thiago@email.com")

    resposta = client.post("/registro/", data=DADOS)

    assert resposta.status_code == 303
    assert resposta.headers["location"] == "/login"
    usuario_criado = usuario_repo.criar_usuario.await_args.args[0]
    assert usuario_criado.email == "thiago@email.com"


def test_registro_com_erro_nao_devolve_a_senha_na_pagina(client):
    resposta = client.post("/registro/", data={**DADOS, "senha": "segredo-123", "confirma_senha": "outra"})

    assert "segredo-123" not in resposta.text
