"""
Testes de integração: aqui usamos um banco SQLite de verdade, criado numa
pasta temporária (tmp_path), para conferir que o SQL dos repositórios funciona.
Como os métodos são async, usamos asyncio.run() para executá-los.
"""
import asyncio
import sqlite3

from app.banco_de_dados.local import BancoDeDadosLocal
from app.banco_de_dados.usuario_repositorio import UsuarioRepositorio
from app.banco_de_dados.sessao_repositorio import SessaoRepositorio
from app.banco_de_dados.cliente_repositorio import ClienteRepositorio
from app.modelos.usuario import UsuarioCriarAtualizar
from app.modelos.cliente import ClienteCriarAtualizar


def test_usuario_e_salvo_com_senha_em_hash(tmp_path):
    banco = BancoDeDadosLocal(nome_arquivo=str(tmp_path / "teste.db"))
    repo = UsuarioRepositorio(banco)

    asyncio.run(repo.criar_usuario(UsuarioCriarAtualizar(nome="Thiago", email="t@email.com", senha="minhasenha")))

    senha_no_banco = sqlite3.connect(tmp_path / "teste.db").execute("SELECT senha FROM usuarios").fetchone()[0]
    assert senha_no_banco != "minhasenha"
    assert asyncio.run(repo.autenticar_usuario("t@email.com", "minhasenha")).nome == "Thiago"
    assert asyncio.run(repo.autenticar_usuario("t@email.com", "errada")) is None


def test_ciclo_de_vida_da_sessao(tmp_path):
    repo = SessaoRepositorio(BancoDeDadosLocal(nome_arquivo=str(tmp_path / "teste.db")))

    token = asyncio.run(repo.criar_sessao(usuario_id=5))
    assert asyncio.run(repo.buscar_usuario_id(token)) == 5

    asyncio.run(repo.deletar_sessao(token))
    assert asyncio.run(repo.buscar_usuario_id(token)) is None


def test_crud_de_clientes(tmp_path):
    repo = ClienteRepositorio(BancoDeDadosLocal(nome_arquivo=str(tmp_path / "teste.db")))

    criado = asyncio.run(repo.criar_cliente(ClienteCriarAtualizar(nome="Ana", email="a@email.com", telefone="1")))
    assert asyncio.run(repo.obter_cliente(criado.id_)).nome == "Ana"

    asyncio.run(repo.atualizar_cliente(criado.id_, ClienteCriarAtualizar(nome="Ana Paula", email="a@email.com", telefone="1")))
    assert asyncio.run(repo.obter_cliente(criado.id_)).nome == "Ana Paula"

    assert asyncio.run(repo.deletar_cliente(criado.id_)) is True
    assert asyncio.run(repo.listar_clientes()) == []
