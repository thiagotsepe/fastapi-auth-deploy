import hashlib
import hmac
import secrets

# Quantas vezes o algoritmo repete o cálculo. Quanto maior, mais lento
# fica para um atacante testar milhões de senhas.
ITERACOES = 600_000


def gerar_hash_senha(senha: str) -> str:
    """Transforma a senha em um hash irreversível, com um 'sal' aleatório."""
    sal = secrets.token_hex(16)
    hash_ = hashlib.pbkdf2_hmac("sha256", senha.encode(), bytes.fromhex(sal), ITERACOES).hex()
    return f"pbkdf2_sha256${ITERACOES}${sal}${hash_}"


def verificar_senha(senha: str, senha_salva: str) -> bool:
    """Calcula o hash da senha digitada e compara com o hash salvo no banco."""
    try:
        _algoritmo, iteracoes, sal, hash_salvo = senha_salva.split("$")
    except ValueError:
        return False
    hash_ = hashlib.pbkdf2_hmac("sha256", senha.encode(), bytes.fromhex(sal), int(iteracoes)).hex()
    return hmac.compare_digest(hash_, hash_salvo)


def gerar_token_sessao() -> str:
    """Gera um token aleatório e impossível de adivinhar para cada login."""
    return secrets.token_urlsafe(32)
