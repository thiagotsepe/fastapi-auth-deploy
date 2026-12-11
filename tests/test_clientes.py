"""Testes da API de clientes (/api/clientes), com o repositório substituído por AsyncMock."""
from app.modelos.cliente import Cliente, ClienteCriarAtualizar


def test_listar_clientes_retorna_lista(client_logado, cliente_repo):
    # Arrange: dizemos o que o repositório falso vai responder
    cliente_repo.listar_clientes.return_value = [
        Cliente(id_=1, nome="Ana", email="ana@email.com", telefone="45999990000"),
    ]

    # Act: chamamos a rota de verdade
    resposta = client_logado.get("/api/clientes/")

    # Assert: conferimos a resposta e se o repositório foi chamado com await
    assert resposta.status_code == 200
    assert resposta.json() == [
        {"id_": 1, "nome": "Ana", "email": "ana@email.com", "telefone": "45999990000"}
    ]
    cliente_repo.listar_clientes.assert_awaited_once()


def test_obter_cliente_inexistente_retorna_404(client_logado, cliente_repo):
    cliente_repo.obter_cliente.return_value = None

    resposta = client_logado.get("/api/clientes/99")

    assert resposta.status_code == 404
    assert resposta.json() == {"detail": "Cliente não encontrado!"}
    cliente_repo.obter_cliente.assert_awaited_once_with(99)


def test_criar_cliente_retorna_201(client_logado, cliente_repo):
    cliente_repo.criar_cliente.return_value = Cliente(
        id_=7, nome="Bruno", email="bruno@email.com", telefone="45988880000"
    )
    dados = {"nome": "Bruno", "email": "bruno@email.com", "telefone": "45988880000"}

    resposta = client_logado.post("/api/clientes/", json=dados)

    assert resposta.status_code == 201
    assert resposta.json()["id_"] == 7
    # Confere que a rota repassou os dados certos para o repositório
    cliente_repo.criar_cliente.assert_awaited_once_with(ClienteCriarAtualizar(**dados))


def test_criar_cliente_sem_telefone_retorna_422(client_logado, cliente_repo):
    # O Pydantic recusa o pedido antes de chegar ao repositório
    resposta = client_logado.post("/api/clientes/", json={"nome": "Bruno", "email": "b@email.com"})

    assert resposta.status_code == 422
    cliente_repo.criar_cliente.assert_not_awaited()


def test_atualizar_cliente_inexistente_retorna_404(client_logado, cliente_repo):
    cliente_repo.atualizar_cliente.return_value = None
    dados = {"nome": "Bruno", "email": "bruno@email.com", "telefone": "45988880000"}

    resposta = client_logado.put("/api/clientes/99", json=dados)

    assert resposta.status_code == 404


def test_deletar_cliente_retorna_204(client_logado, cliente_repo):
    cliente_repo.deletar_cliente.return_value = True

    resposta = client_logado.delete("/api/clientes/1")

    assert resposta.status_code == 204
    cliente_repo.deletar_cliente.assert_awaited_once_with(1)


def test_deletar_cliente_inexistente_retorna_404(client_logado, cliente_repo):
    cliente_repo.deletar_cliente.return_value = False

    resposta = client_logado.delete("/api/clientes/99")

    assert resposta.status_code == 404
