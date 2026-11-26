"""Testes unitários de QA para o módulo validacoes.py.

Técnicas aplicadas:
- Particionamento em Classes de Equivalência (válidas e inválidas)
- Análise de Valor-Limite (Boundary Value Analysis - BVA)
- Testes parametrizados e robustez contra entradas nulas/malformadas
"""
import io
import zipfile
import pytest
from validacoes import (
    CATEGORIAS,
    DOMINIOS_PERMITIDOS,
    LIMITE_BYTES,
    validar_categoria,
    validar_conteudo_zip,
    validar_email,
    validar_extensao,
    validar_nota,
    validar_senha,
    validar_tamanho,
    validar_titulo,
)


class TestValidarEmail:
    """RN08: Formato de e-mail válido e domínio pertencente aos provedores aceitos."""

    @pytest.mark.parametrize("dominio", DOMINIOS_PERMITIDOS)
    def test_aceita_todos_os_provedores_homologados(self, dominio):
        assert validar_email(f"usuario.teste_123+tag@{dominio}") is True

    @pytest.mark.parametrize("email", [
        "  USUARIO@GMAIL.COM  ",
        "User.Name@Outlook.com",
        "conta-1@proton.me",
        "dev_fgc@tutanota.com",
    ])
    def test_normaliza_espacos_e_maiusculas(self, email):
        assert validar_email(email) is True

    @pytest.mark.parametrize("email_invalido", [
        None,
        "",
        "   ",
        "sem-arroba.gmail.com",
        "@gmail.com",
        "usuario@",
        "usuario@yahoo.com",
        "usuario@empresa.com.br",
        "usuario@gmail.com.br",
        "usuario@sub.gmail.com",
        "usu ario@gmail.com",
        "usuario@@gmail.com",
        "usuario@gmail",
    ])
    def test_recusa_formatos_invalidos_e_provedores_nao_listados(self, email_invalido):
        assert validar_email(email_invalido) is False


class TestValidarSenha:
    """RN02: Mínimo de 8 caracteres, com maiúscula, minúscula, número e especial."""

    @pytest.mark.parametrize("senha,esperado", [
        ("Aa1!aa", False),     # 6 caracteres (abaixo do limite)
        ("Aa1!aaa", False),    # 7 caracteres (limite inferior inválido - BVA)
        ("Aa1!aaaa", True),    # 8 caracteres (limite inferior válido - BVA)
        ("Aa1!aaaaa", True),   # 9 caracteres (acima do limite - BVA)
        ("S3nh@_F0rt3_Longa_2026!", True),
    ])
    def test_analise_valor_limite_comprimento(self, senha, esperado):
        assert validar_senha(senha) is esperado

    @pytest.mark.parametrize("senha_invalida", [
        None,
        "",
        "        ",
        "senha@123",   # falta letra maiúscula
        "SENHA@123",   # falta letra minúscula
        "Senha@abc",   # falta número
        "Senha1234",   # falta caractere especial
        "Senha 123",   # espaço em branco não conta como caractere especial
        "Senha\t123",  # tabulação não conta como caractere especial
    ])
    def test_recusa_ausencia_de_qualquer_classe_de_caractere(self, senha_invalida):
        assert validar_senha(senha_invalida) is False


class TestValidarExtensao:
    """RN03: O upload aceita somente arquivos .zip."""

    @pytest.mark.parametrize("nome", [
        "jogo.zip",
        "JOGO.ZIP",
        "Meu.Jogo.v1.0.ZiP",
        ".zip",
    ])
    def test_aceita_extensao_zip_case_insensitive(self, nome):
        assert validar_extensao(nome) is True

    @pytest.mark.parametrize("nome_invalido", [
        None,
        "",
        "jogo.rar",
        "jogo.7z",
        "instalador.exe",
        "jogo.zip.exe",
        "jogo.zip.txt",
        "zip",
    ])
    def test_recusa_outras_extensoes_e_dupla_extensao(self, nome_invalido):
        assert validar_extensao(nome_invalido) is False


class TestValidarTamanho:
    """RN04: Tamanho > 0 e <= 100 MB (104.857.600 bytes)."""

    @pytest.mark.parametrize("tamanho,esperado", [
        (-1024, False),             # negativo
        (-1, False),                # limite negativo
        (0, False),                 # arquivo vazio (limite inválido - BVA)
        (1, True),                  # 1 byte (limite mínimo válido - BVA)
        (5 * 1024 * 1024, True),    # 5 MB (classe nominal)
        (LIMITE_BYTES - 1, True),   # 100 MB - 1 byte (BVA)
        (LIMITE_BYTES, True),       # exatamente 100 MB = 104.857.600 bytes (BVA)
        (LIMITE_BYTES + 1, False),  # 100 MB + 1 byte = 104.857.601 bytes (BVA)
        (LIMITE_BYTES * 2, False),  # 200 MB
    ])
    def test_analise_valor_limite_bytes(self, tamanho, esperado):
        assert validar_tamanho(tamanho) is esperado


class TestValidarTitulo:
    """RN05: O título do jogo é obrigatório."""

    @pytest.mark.parametrize("titulo", [
        "A",
        "Teeworlds",
        "  Jogo com Espaços  ",
        "12345",
    ])
    def test_aceita_titulos_preenchidos(self, titulo):
        assert validar_titulo(titulo) is True

    @pytest.mark.parametrize("titulo_invalido", [
        None,
        "",
        "   ",
        "\t\n ",
    ])
    def test_recusa_titulos_vazios_ou_apenas_espacos(self, titulo_invalido):
        assert validar_titulo(titulo_invalido) is False


class TestValidarCategoria:
    """Extensão RF04: Categorias válidas preservadas; inválidas convertem para 'Outros'."""

    @pytest.mark.parametrize("categoria", CATEGORIAS)
    def test_preserva_todas_as_categorias_validas(self, categoria):
        assert validar_categoria(categoria) == categoria

    @pytest.mark.parametrize("categoria_invalida", [
        None,
        "",
        "acao",
        "RPG",
        "Terror",
        123,
    ])
    def test_converte_categoria_invalida_para_outros(self, categoria_invalida):
        assert validar_categoria(categoria_invalida) == "Outros"


class TestValidarNota:
    """RN09: Avaliação de 1 a 5 estrelas (Análise de Valor-Limite)."""

    @pytest.mark.parametrize("nota,esperado", [
        (-1, False),
        (0, False),       # limite inferior inválido (BVA)
        (1, True),        # limite inferior válido (BVA)
        (3, True),        # valor nominal
        (5, True),        # limite superior válido (BVA)
        (6, False),       # limite superior inválido (BVA)
        ("1", True),
        ("5", True),
        ("0", False),
        ("6", False),
        ("3.5", False),
        ("abc", False),
        ("", False),
        (None, False),
        (True, False),
    ])
    def test_analise_valor_limite_nota_estrelas(self, nota, esperado):
        assert validar_nota(nota) is esperado


class TestValidarConteudoZip:
    """RN03 (Integridade): Garante que arquivos falsos renomeados para .zip são rejeitados."""

    def test_aceita_stream_e_arquivo_zip_valido(self, tmp_path):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("jogo.txt", "conteudo")
        buf.seek(0)
        assert validar_conteudo_zip(buf) is True

        arq_zip = tmp_path / "valido.zip"
        arq_zip.write_bytes(buf.getvalue())
        assert validar_conteudo_zip(str(arq_zip)) is True

    @pytest.mark.parametrize("conteudo_falso", [
        b"",
        b"MZ\x90\x00\x03\x00\x00\x00",  # executável .exe renomeado para .zip
        b"texto simples renomeado para .zip",
        b"\x89PNG\r\n\x1a\n",            # imagem renomeada para .zip
    ])
    def test_recusa_arquivos_falsos_renomeados_para_zip(self, conteudo_falso, tmp_path):
        assert validar_conteudo_zip(io.BytesIO(conteudo_falso)) is False
        falso_path = tmp_path / "falso.zip"
        falso_path.write_bytes(conteudo_falso)
        assert validar_conteudo_zip(str(falso_path)) is False
        assert validar_conteudo_zip(None) is False
        assert validar_conteudo_zip(str(tmp_path / "nao_existe.zip")) is False


