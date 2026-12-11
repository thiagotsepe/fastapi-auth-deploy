from datetime import datetime, timezone

from app.banco_de_dados.local import BancoDeDadosLocal
from app.seguranca import gerar_token_sessao


class SessaoRepositorio:
    def __init__(self, banco_de_dados: BancoDeDadosLocal):
        self.bd = banco_de_dados

    async def criar_sessao(self, usuario_id: int) -> str:
        token = gerar_token_sessao()
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "INSERT INTO sessoes (token, usuario_id, criada_em) VALUES (?, ?, ?)",
                (token, usuario_id, datetime.now(timezone.utc).isoformat()),
            )
        return token

    async def buscar_usuario_id(self, token: str) -> int | None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute("SELECT usuario_id FROM sessoes WHERE token = ?", (token,))
            linha = cursor.fetchone()
            return linha[0] if linha else None

    async def deletar_sessao(self, token: str) -> None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute("DELETE FROM sessoes WHERE token = ?", (token,))
