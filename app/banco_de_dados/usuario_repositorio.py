from app.banco_de_dados.local import BancoDeDadosLocal
from app.modelos.usuario import Usuario, UsuarioCriarAtualizar
from app.seguranca import gerar_hash_senha, verificar_senha

class UsuarioRepositorio:
    def __init__(self, banco_de_dados: BancoDeDadosLocal):
        self.bd = banco_de_dados

    async def autenticar_usuario(self, email: str, senha: str) -> Usuario | None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute("SELECT id, nome, email, senha FROM usuarios WHERE email = ?", (email,))
            linha = cursor.fetchone()
            if linha and verificar_senha(senha, linha[3]):
                return Usuario(id_=linha[0], nome=linha[1], email=linha[2])
            return None

    async def buscar_usuario_por_email(self, email: str) -> Usuario | None:
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute("SELECT id, nome, email FROM usuarios WHERE email = ?", (email,))
            linha = cursor.fetchone()
            if linha:
                return Usuario(id_=linha[0], nome=linha[1], email=linha[2])
            return None

    async def criar_usuario(self, usuario_criar: UsuarioCriarAtualizar) -> Usuario:
        senha_hash = gerar_hash_senha(usuario_criar.senha)
        with self.bd.conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute("INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)", (usuario_criar.nome, usuario_criar.email, senha_hash))
            id_ = cursor.lastrowid
            return Usuario(id_=id_, nome=usuario_criar.nome, email=usuario_criar.email)
