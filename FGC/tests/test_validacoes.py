from validacoes import (
    CATEGORIAS,
    DOMINIOS_PERMITIDOS,
    LIMITE_BYTES,
    validar_categoria,
    validar_email,
    validar_extensao,
    validar_senha,
    validar_tamanho,
    validar_titulo,
)
from capas import _tipo, capa_de_arquivo, extrair_capa, salvar_imagem
from rastro import rastro


def test_ct03_senha_valor_limite():
    assert validar_senha("Aa1!aaa") is False   # 7 caracteres: recusa
    assert validar_senha("Aa1!aaaa") is True   # 8 caracteres: aceita


def test_senha_precisa_dos_quatro_tipos_de_caractere():
    assert validar_senha("senha@123") is False  # sem maiúscula
    assert validar_senha("SENHA@123") is False  # sem minúscula
    assert validar_senha("Senha@abc") is False  # sem número
    assert validar_senha("Senha1234") is False  # sem caractere especial
    assert validar_senha("Senha 123") is False  # espaço não é caractere especial
    assert validar_senha(None) is False         # entrada nula


def test_ct19_email_so_de_provedores_aceitos():
    for dominio in DOMINIOS_PERMITIDOS:
        assert validar_email(f"pessoa@{dominio}") is True
    assert validar_email("PESSOA@Outlook.com") is True
    assert validar_email("abc@abc.com") is False
    assert validar_email("sem-arroba.gmail.com") is False
    assert validar_email(None) is False


def test_ct09_tamanho_valor_limite():
    assert validar_tamanho(0) is False             # 0 bytes: recusa
    assert validar_tamanho(1) is True              # 1 byte: aceita
    assert validar_tamanho(LIMITE_BYTES) is True   # exatamente 100 MB: aceita
    assert validar_tamanho(LIMITE_BYTES + 1) is False  # 1 byte a mais: recusa


def test_categoria_invalida_vira_outros():
    for cat in CATEGORIAS:
        assert validar_categoria(cat) == cat
    assert validar_categoria("Inexistente") == "Outros"
    assert validar_categoria(None) == "Outros"


def test_extensao_aceita_so_zip():
    assert validar_extensao("jogo.zip") is True
    assert validar_extensao("JOGO.ZIP") is True
    assert validar_extensao("programa.exe") is False
    assert validar_extensao("jogo.zip.exe") is False
    assert validar_extensao(None) is False


def test_titulo_obrigatorio():
    assert validar_titulo("Meu jogo") is True
    assert validar_titulo("   ") is False
    assert validar_titulo(None) is False


def test_capas_formatos_e_limites(tmp_path):
    png = b"\x89PNG\r\n\x1a\n" + b"0" * 20
    jpg = b"\xff\xd8\xff\xe0" + b"0" * 20
    webp = b"RIFF\x10\x00\x00\x00WEBP" + b"0" * 20
    assert _tipo(png) == ".png"
    assert _tipo(jpg) == ".jpg"
    assert _tipo(webp) == ".webp"
    assert _tipo(b"invalido") is None

    arq_jpg = tmp_path / "teste.jpg"
    arq_jpg.write_bytes(jpg)
    salvo = capa_de_arquivo(str(arq_jpg), str(tmp_path / "capas"))
    assert salvo is not None and salvo.endswith(".jpg")
    assert capa_de_arquivo(str(tmp_path / "inexistente.png"), str(tmp_path / "capas")) is None
    assert salvar_imagem(b"invalido", str(tmp_path / "capas")) is None
    assert extrair_capa(str(arq_jpg), str(tmp_path / "capas")) is None


def test_rastro_modo_demo(monkeypatch, capsys):
    monkeypatch.setenv("FGC_DEMO", "1")
    rastro("evento de teste")
    assert "[FGC] evento de teste" in capsys.readouterr().out
