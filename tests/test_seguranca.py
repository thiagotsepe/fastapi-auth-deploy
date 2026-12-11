"""Testes das funções de segurança: hash de senha e token de sessão."""
from app.seguranca import gerar_hash_senha, verificar_senha, gerar_token_sessao


def test_hash_nao_guarda_a_senha_original():
    hash_ = gerar_hash_senha("minhasenha")

    assert "minhasenha" not in hash_
    assert hash_.startswith("pbkdf2_sha256$")


def test_verificar_senha_correta_e_errada():
    hash_ = gerar_hash_senha("minhasenha")

    assert verificar_senha("minhasenha", hash_) is True
    assert verificar_senha("outrasenha", hash_) is False


def test_mesma_senha_gera_hashes_diferentes():
    # Por causa do "sal" aleatório, dois usuários com a mesma senha
    # ficam com hashes diferentes no banco
    assert gerar_hash_senha("123456") != gerar_hash_senha("123456")


def test_senha_antiga_sem_hash_nao_e_aceita():
    # Usuários criados antes desta versão têm a senha em texto puro no banco
    assert verificar_senha("minhasenha", "minhasenha") is False


def test_tokens_de_sessao_sao_unicos_e_longos():
    tokens = {gerar_token_sessao() for _ in range(100)}

    assert len(tokens) == 100
    assert all(len(token) >= 40 for token in tokens)
