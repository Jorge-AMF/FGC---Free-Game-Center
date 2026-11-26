"""Testes de rotas, fluxos de negócio, segurança e tratamento de erros (app.py)."""
import io
import sqlite3
import zipfile

EMAIL = "qa.tester@gmail.com"
SENHA = "Senha@123"


def criar_zip_memoria(arquivos=None):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for nome, conteudo in (arquivos or {"jogo.txt": b"dados"}).items():
            z.writestr(nome, conteudo)
    buf.seek(0)
    return buf


class TestCadastroELoginQA:
    """Casos de teste para RF01 (Cadastro) e RF02 (Login/Logout)."""

    def test_get_paginas_autenticacao(self, cliente):
        assert cliente.get("/cadastro").status_code == 200
        assert cliente.get("/login").status_code == 200

    def test_cadastro_recusa_nome_vazio_e_senha_fraca(self, cliente):
        r_nome = cliente.post("/cadastro", data={"nome": "   ", "email": EMAIL, "senha": SENHA})
        assert "Informe o seu nome.".encode() in r_nome.data

        r_senha = cliente.post("/cadastro", data={"nome": "QA", "email": EMAIL, "senha": "123"})
        assert "no mínimo 8 caracteres".encode() in r_senha.data

    def test_fluxo_completo_login_perfil_e_logout(self, cliente):
        cliente.post("/cadastro", data={"nome": "QA Tester", "email": EMAIL, "senha": SENHA})
        r_login = cliente.post("/login", data={"email": EMAIL, "senha": SENHA}, follow_redirects=True)
        assert b"QA Tester" in r_login.data

        r_perfil = cliente.get("/perfil")
        assert r_perfil.status_code == 200
        assert b"qa.tester@gmail.com" in r_perfil.data

        r_logout = cliente.get("/logout", follow_redirects=True)
        assert b"Entrar" in r_logout.data


class TestPublicacaoListagemEDownloadQA:
    """Casos de teste para RF03 (Publicar), RF04 (Listar/Buscar) e RF05 (Baixar)."""

    def _autenticar(self, cliente):
        cliente.post("/cadastro", data={"nome": "Dev", "email": EMAIL, "senha": SENHA})
        cliente.post("/login", data={"email": EMAIL, "senha": SENHA})

    def test_acesso_protegido_sem_sessao_redireciona_para_login(self, cliente):
        assert cliente.get("/perfil").status_code == 302
        assert cliente.get("/publicar").status_code == 302
        assert cliente.post("/jogo/1/retirar").status_code == 302

    def test_publicar_validacoes_de_formulario(self, cliente):
        self._autenticar(cliente)
        assert cliente.get("/publicar").status_code == 200

        # Sem título
        r_sem_titulo = cliente.post(
            "/publicar",
            data={"titulo": "  ", "arquivo": (criar_zip_memoria(), "jogo.zip")},
            content_type="multipart/form-data",
        )
        assert "O título é obrigatório.".encode() in r_sem_titulo.data

        # Sem arquivo selecionado
        r_sem_arq = cliente.post(
            "/publicar",
            data={"titulo": "Jogo Valido", "arquivo": (io.BytesIO(b""), "")},
            content_type="multipart/form-data",
        )
        assert "Escolha um arquivo .zip.".encode() in r_sem_arq.data

        # Arquivo .zip com 0 bytes (RN04)
        r_vazio = cliente.post(
            "/publicar",
            data={"titulo": "Jogo Vazio", "arquivo": (io.BytesIO(b""), "vazio.zip")},
            content_type="multipart/form-data",
        )
        assert "Tamanho inválido".encode() in r_vazio.data

    def test_busca_por_termo_e_categoria_invalida_na_url(self, cliente):
        self._autenticar(cliente)
        cliente.post(
            "/publicar",
            data={"titulo": "Space Shooter", "categoria": "Ação", "arquivo": (criar_zip_memoria(), "s.zip")},
            content_type="multipart/form-data",
        )
        cliente.post(
            "/publicar",
            data={"titulo": "Xadrez Master", "categoria": "Estratégia", "arquivo": (criar_zip_memoria(), "x.zip")},
            content_type="multipart/form-data",
        )

        # Busca por texto
        r_busca = cliente.get("/", query_string={"q": "Xadrez"})
        assert b"Xadrez Master" in r_busca.data
        assert b"Space Shooter" not in r_busca.data

        # Categoria inválida na query string deve exibir todos
        r_cat_inv = cliente.get("/", query_string={"categoria": "CategoriaFalsa"})
        assert b"Space Shooter" in r_cat_inv.data
        assert b"Xadrez Master" in r_cat_inv.data

    def test_erros_404_e_413_personalizados(self, cliente):
        assert cliente.get("/jogo/999").status_code == 404
        assert cliente.get("/rota-inexistente").status_code == 404

        # Simula limite de payload HTTP 413 reduzindo MAX_CONTENT_LENGTH temporariamente
        cliente.application.config["MAX_CONTENT_LENGTH"] = 50
        self._autenticar(cliente)
        r_413 = cliente.post(
            "/publicar",
            data={"titulo": "Grande", "arquivo": (io.BytesIO(b"x" * 200), "g.zip")},
            content_type="multipart/form-data",
        )
        assert r_413.status_code == 413
        assert "grande demais".encode() in r_413.data

