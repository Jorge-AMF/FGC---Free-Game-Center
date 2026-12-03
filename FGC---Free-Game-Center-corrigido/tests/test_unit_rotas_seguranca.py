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

    def test_recusa_arquivo_falso_renomeado_para_zip(self, cliente):
        self._autenticar(cliente)
        r_falso = cliente.post(
            "/publicar",
            data={"titulo": "Falso Zip", "arquivo": (io.BytesIO(b"nao eh um zip real"), "falso.zip")},
            content_type="multipart/form-data",
        )
        assert "não é um pacote .zip válido".encode() in r_falso.data

    def test_contador_downloads_e_hash_sha256(self, cliente):
        self._autenticar(cliente)
        cliente.post(
            "/publicar",
            data={"titulo": "Jogo SHA", "categoria": "Ação", "arquivo": (criar_zip_memoria(), "sha.zip")},
            content_type="multipart/form-data",
        )
        pagina_antes = cliente.get("/jogo/1").data
        assert b"0 downloads" in pagina_antes
        assert b"Integridade (SHA-256):" in pagina_antes

        assert cliente.get("/baixar/1").status_code == 200
        assert b"1 download" in cliente.get("/jogo/1").data
        assert cliente.get("/baixar/1").status_code == 200
        assert b"2 downloads" in cliente.get("/jogo/1").data

    def test_avaliacao_estrelas_e_atualizacao_de_voto(self, cliente):
        self._autenticar(cliente)
        cliente.post(
            "/publicar",
            data={"titulo": "Jogo Estrelas", "categoria": "Puzzle", "arquivo": (criar_zip_memoria(), "e.zip")},
            content_type="multipart/form-data",
        )
        # Nota inválida (fora de 1..5)
        r_inv = cliente.post("/jogo/1/avaliar", data={"nota": "6"}, follow_redirects=True)
        assert "nota válida de 1 a 5".encode() in r_inv.data

        # Nota válida (5 estrelas) e depois atualização do mesmo usuário para 4 estrelas
        r_ok = cliente.post("/jogo/1/avaliar", data={"nota": "5"}, follow_redirects=True)
        assert "Avaliação registrada!".encode() in r_ok.data
        assert b"5.0 (1)" in r_ok.data

        r_atualiza = cliente.post("/jogo/1/avaliar", data={"nota": "4"}, follow_redirects=True)
        assert b"4.0 (1)" in r_atualiza.data
        assert cliente.post("/jogo/999/avaliar", data={"nota": "5"}).status_code == 404

        # Sem login redireciona
        cliente.get("/logout")
        assert cliente.post("/jogo/1/avaliar", data={"nota": "5"}).status_code == 302

    def test_editar_jogo_pelo_dono_e_bloqueio_de_terceiros(self, cliente):
        self._autenticar(cliente)
        cliente.post(
            "/publicar",
            data={"titulo": "Titulo Antigo", "categoria": "Outros", "arquivo": (criar_zip_memoria(), "ed.zip")},
            content_type="multipart/form-data",
        )
        assert cliente.get("/jogo/1/editar").status_code == 200

        # Título vazio ao editar
        r_vazio = cliente.post("/jogo/1/editar", data={"titulo": "  ", "descricao": "Nova", "categoria": "Ação"})
        assert "O título é obrigatório.".encode() in r_vazio.data

        # Edição válida
        r_ed = cliente.post(
            "/jogo/1/editar",
            data={"titulo": "Titulo Novo", "descricao": "Descricao atualizada", "categoria": "Ação"},
            follow_redirects=True,
        )
        assert b"Dados do jogo atualizados!" in r_ed.data
        assert b"Titulo Novo" in cliente.get("/jogo/1").data

        # Outro usuário não pode editar
        cliente.get("/logout")
        assert cliente.get("/jogo/1/editar").status_code == 302
        cliente.post("/cadastro", data={"nome": "Outro", "email": "outro@gmail.com", "senha": SENHA})
        cliente.post("/login", data={"email": "outro@gmail.com", "senha": SENHA})
        assert cliente.get("/jogo/1/editar").status_code == 404
        assert cliente.post("/jogo/1/editar", data={"titulo": "Hack"}).status_code == 404

    def test_healthcheck_e_headers_de_seguranca_owasp(self, cliente):
        r = cliente.get("/health")
        assert r.status_code == 200
        dados = r.get_json()
        assert dados["status"] == "ok" and dados["banco"] == "conectado"
        assert r.headers.get("X-Content-Type-Options") == "nosniff"
        assert r.headers.get("X-Frame-Options") == "DENY"
        assert r.headers.get("Referrer-Policy") == "same-origin"




class TestControleAcessoBiblioteca:
    """CT27 / BUG-001: as rotas da biblioteca local exigem login."""

    ROTAS = [("get", "/biblioteca"), ("post", "/biblioteca/pasta"), ("post", "/biblioteca/instalar/1"),
             ("post", "/biblioteca/jogar/1"), ("post", "/biblioteca/local/1"), ("post", "/biblioteca/desinstalar/1")]

    def test_biblioteca_sem_login_redireciona_para_login(self, cliente, tmp_path):
        pasta = tmp_path / "pasta_do_anonimo"
        for metodo, rota in self.ROTAS:
            resposta = getattr(cliente, metodo)(rota, data={"pasta": str(pasta)})
            assert resposta.status_code == 302, rota
            assert "/login" in resposta.headers["Location"], rota
        assert not pasta.exists()
