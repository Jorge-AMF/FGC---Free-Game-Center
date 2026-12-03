import io
import sqlite3

EMAIL, SENHA = "teste1@gmail.com", "Senha@123"


def cadastrar(c, email=EMAIL):
    return c.post("/cadastro", data={"nome": "Teste Um", "email": email, "senha": SENHA},
                  follow_redirects=True)


def entrar(c, senha=SENHA):
    return c.post("/login", data={"email": EMAIL, "senha": senha}, follow_redirects=True)


def test_ct02_email_repetido(cliente):
    cadastrar(cliente)
    r = cadastrar(cliente)
    assert "E-mail já cadastrado".encode() in r.data


def test_ct06_login_senha_incorreta(cliente):
    cadastrar(cliente)
    r = entrar(cliente, senha="errada999")
    assert "E-mail ou senha incorretos".encode() in r.data
    assert b"Publicar jogo" not in r.data  # não entrou


def test_ct08_recusa_exe(cliente):
    cadastrar(cliente)
    entrar(cliente)
    r = cliente.post("/publicar",
                     data={"titulo": "Jogo", "arquivo": (io.BytesIO(b"x"), "programa.exe")},
                     content_type="multipart/form-data", follow_redirects=True)
    assert "só são aceitos arquivos .zip".encode() in r.data


def test_ct07_ct14_publicar_e_baixar_igual(cliente):
    cadastrar(cliente)
    entrar(cliente)
    buf = pacote({"jogo.txt": "conteudo do jogo" * 100})
    conteudo = buf.getvalue()
    r = cliente.post("/publicar",
                     data={"titulo": "Jogo Teste", "arquivo": (io.BytesIO(conteudo), "jogo.zip")},
                     content_type="multipart/form-data", follow_redirects=True)
    assert b"Jogo publicado" in r.data
    baixado = cliente.get("/baixar/1")
    assert baixado.data == conteudo  # arquivo baixado idêntico ao enviado
    inicio = cliente.get("/").data
    assert b"Jogo Teste" in inicio  # aparece na página inicial
    assert b"<svg" in inicio         # com capa automática


def publicar(c, titulo, categoria):
    return c.post("/publicar", data={"titulo": titulo, "categoria": categoria,
                                     "arquivo": (pacote({"j.txt": "x" * 100}), "j.zip")},
                  content_type="multipart/form-data", follow_redirects=True)


def test_ct16_filtra_por_categoria(cliente):
    cadastrar(cliente)
    entrar(cliente)
    publicar(cliente, "Jogo de Acao", "Ação")
    publicar(cliente, "Jogo de Puzzle", "Puzzle")
    r = cliente.get("/", query_string={"categoria": "Ação"})
    assert b"Jogo de Acao" in r.data
    assert b"Jogo de Puzzle" not in r.data


def test_ct04_senha_guardada_com_hash(cliente):
    cadastrar(cliente)
    banco = cliente.application.config["BANCO"]
    guardada = sqlite3.connect(banco).execute(
        "SELECT senha_hash FROM usuarios WHERE email = ?", (EMAIL,)).fetchone()[0]
    assert guardada != SENHA and SENHA not in guardada  # nunca em texto puro


def test_ct11_publicar_sem_login_vai_para_o_login(cliente):
    r = cliente.get("/publicar")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_ct15_jogo_inexistente_da_erro_amigavel(cliente):
    r = cliente.get("/baixar/9999")
    assert r.status_code == 404
    assert "não encontrada".encode() in r.data


def test_ct17_retirar_o_proprio_jogo(cliente):
    cadastrar(cliente)
    entrar(cliente)
    publicar(cliente, "Meu Jogo", "Ação")
    assert b"Meu Jogo" in cliente.get("/perfil").data
    r = cliente.post("/jogo/1/retirar", follow_redirects=True)
    assert b"Jogo retirado" in r.data
    assert b"Meu Jogo" not in cliente.get("/").data
    assert cliente.get("/baixar/1").status_code == 404


def test_ct17_outro_usuario_nao_retira(cliente):
    cadastrar(cliente)
    entrar(cliente)
    publicar(cliente, "Jogo do Layo", "Ação")
    cliente.get("/logout")
    cadastrar(cliente, email="outro@gmail.com")
    cliente.post("/login", data={"email": "outro@gmail.com", "senha": SENHA})
    assert cliente.post("/jogo/1/retirar").status_code == 404
    assert b"Jogo do Layo" in cliente.get("/").data


def pacote(arquivos):
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for nome, dados in arquivos.items():
            z.writestr(nome, dados)
    buf.seek(0)
    return buf


def test_ct18_capa_vem_da_imagem_do_zip(cliente):
    cadastrar(cliente)
    entrar(cliente)
    imagem = b"\x89PNG\r\n\x1a\n" + b"0" * 50
    cliente.post("/publicar", data={"titulo": "Com Imagem", "categoria": "Ação",
                                    "arquivo": (pacote({"jogo/index.html": "x", "jogo/screenshot.png": imagem}), "jogo.zip")},
                 content_type="multipart/form-data", follow_redirects=True)
    assert b"capas/up_" in cliente.get("/").data


def test_ct18_sem_imagem_usa_capa_automatica(cliente):
    cadastrar(cliente)
    entrar(cliente)
    cliente.post("/publicar", data={"titulo": "Sem Imagem", "categoria": "Ação",
                                    "arquivo": (pacote({"index.html": "x"}), "jogo.zip")},
                 content_type="multipart/form-data", follow_redirects=True)
    inicio = cliente.get("/").data
    assert b"<svg" in inicio and b"capas/up_" not in inicio


def test_ct19_cadastro_com_email_de_provedor_nao_aceito(cliente):
    r = cadastrar(cliente, email="abc@abc.com")
    assert b"provedores" in r.data
    assert b"Conta criada" not in r.data
