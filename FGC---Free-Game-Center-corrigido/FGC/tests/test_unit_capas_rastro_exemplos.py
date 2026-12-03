"""Testes unitários de QA para os módulos capas.py, rastro.py e exemplos.py."""
import os
import sqlite3
import zipfile
import pytest
from capas import (
    LIMITE_IMAGEM,
    _tipo,
    capa_de_arquivo,
    extrair_capa,
    salvar_imagem,
)
from rastro import rastro
from exemplos import carregar_exemplos, escolher_capa

PNG_VALIDO = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
JPG_VALIDO = b"\xff\xd8\xff\xe0" + b"\x00" * 32
WEBP_VALIDO = b"RIFF\x24\x00\x00\x00WEBP" + b"\x00" * 32


class TestDeteccaoTipoImagem:
    """Valida a identificação por magic bytes (assinatura binária)."""

    @pytest.mark.parametrize("dados,ext_esperada", [
        (PNG_VALIDO, ".png"),
        (JPG_VALIDO, ".jpg"),
        (WEBP_VALIDO, ".webp"),
    ])
    def test_identifica_formatos_suportados(self, dados, ext_esperada):
        assert _tipo(dados) == ext_esperada

    @pytest.mark.parametrize("dados_invalidos", [
        b"",
        b"GIF89a",
        b"BM123456",
        b"RIFF\x00\x00\x00\x00WAVE",
        b"texto comum",
    ])
    def test_rejeita_assinaturas_desconhecidas(self, dados_invalidos):
        assert _tipo(dados_invalidos) is None


class TestSalvarECapaDeArquivo:
    """Valida gravação segura e limites de tamanho de imagem (4 MB)."""

    def test_salvar_imagem_valida_cria_arquivo_com_prefixo_up(self, tmp_path):
        nome = salvar_imagem(PNG_VALIDO, str(tmp_path))
        assert nome is not None
        assert nome.startswith("up_") and nome.endswith(".png")
        assert (tmp_path / nome).read_bytes() == PNG_VALIDO

    def test_salvar_imagem_recusa_formato_invalido_ou_acima_de_4mb(self, tmp_path):
        assert salvar_imagem(b"nao_eh_imagem", str(tmp_path)) is None
        acima_4mb = b"\x89PNG\r\n\x1a\n" + b"\x00" * (LIMITE_IMAGEM + 1)
        assert salvar_imagem(acima_4mb, str(tmp_path)) is None

    def test_capa_de_arquivo_existente_e_inexistente(self, tmp_path):
        img_path = tmp_path / "capa.jpg"
        img_path.write_bytes(JPG_VALIDO)
        destino = tmp_path / "capas"
        nome = capa_de_arquivo(str(img_path), str(destino))
        assert nome is not None and nome.endswith(".jpg")
        assert capa_de_arquivo(str(tmp_path / "nao_existe.png"), str(destino)) is None


class TestExtrairCapaDoZip:
    """Valida a extração segura e priorização de capas de dentro de arquivos .zip."""

    def test_prioriza_imagem_com_palavra_chave_no_nome(self, tmp_path):
        zip_path = tmp_path / "jogo.zip"
        with zipfile.ZipFile(zip_path, "w") as z:
            z.writestr("assets/textura_grande.png", PNG_VALIDO + b"\x00" * 500)
            z.writestr("assets/cover_oficial.jpg", JPG_VALIDO)
        nome = extrair_capa(str(zip_path), str(tmp_path / "capas"))
        assert nome is not None and nome.endswith(".jpg")

    def test_ignora_falsa_imagem_e_usa_proxima_candidata_valida(self, tmp_path):
        zip_path = tmp_path / "jogo.zip"
        with zipfile.ZipFile(zip_path, "w") as z:
            z.writestr("cover_corrompida.png", b"bytes_invalidos_nao_png")
            z.writestr("outro.webp", WEBP_VALIDO)
            z.writestr("pasta/", "")
        nome = extrair_capa(str(zip_path), str(tmp_path / "capas"))
        assert nome is not None and nome.endswith(".webp")

    def test_zip_invalido_ou_sem_imagens_retorna_none(self, tmp_path):
        arq_invalido = tmp_path / "corrompido.zip"
        arq_invalido.write_bytes(b"nao eh um zip")
        assert extrair_capa(str(arq_invalido), str(tmp_path / "capas")) is None

        zip_sem_img = tmp_path / "vazio.zip"
        with zipfile.ZipFile(zip_sem_img, "w") as z:
            z.writestr("readme.txt", "apenas texto")
        assert extrair_capa(str(zip_sem_img), str(tmp_path / "capas")) is None


class TestRastroModoDemo:
    """Valida o logger de rastreamento do modo demonstração (FGC_DEMO)."""

    def test_rastro_silencioso_quando_desativado(self, monkeypatch, capsys):
        monkeypatch.delenv("FGC_DEMO", raising=False)
        rastro("mensagem oculta")
        assert capsys.readouterr().out == ""

    def test_rastro_imprime_quando_fgc_demo_ativo(self, monkeypatch, capsys):
        monkeypatch.setenv("FGC_DEMO", "1")
        rastro("teste de rastreamento")
        saida = capsys.readouterr().out
        assert "[FGC] teste de rastreamento" in saida


class TestCarregadorExemplos:
    """Valida a carga de jogos de exemplo e escolha de capas laterais."""

    def test_escolher_capa_usa_imagem_ao_lado_do_zip(self, app, tmp_path):
        zip_path = tmp_path / "meujogo.zip"
        with zipfile.ZipFile(zip_path, "w") as z:
            z.writestr("leia.txt", "ok")
        (tmp_path / "meujogo.png").write_bytes(PNG_VALIDO)
        capa = escolher_capa(app, str(zip_path), str(tmp_path))
        assert capa.startswith("up_") and capa.endswith(".png")

    def test_carregar_exemplos_idempotente_e_ignora_vazio(self, app, tmp_path, monkeypatch):
        import exemplos
        pasta_falsa = tmp_path / "raiz_exemplos"
        pasta_jogos = pasta_falsa / "jogos_exemplo"
        pasta_jogos.mkdir(parents=True)
        monkeypatch.setattr(exemplos, "__file__", str(pasta_falsa / "exemplos.py"))

        # Cria um zip válido do catálogo (teeworlds), um vazio (ignorado) e um arquivo .txt
        zip_valido = pasta_jogos / "teeworlds-demo.zip"
        with zipfile.ZipFile(zip_valido, "w") as z:
            z.writestr("cover.png", PNG_VALIDO)
        (pasta_jogos / "vazio.zip").write_bytes(b"")
        (pasta_jogos / "LEIA-ME.txt").write_text("info")

        assert carregar_exemplos(app) == 1
        # Segunda execução não deve duplicar o jogo já carregado
        assert carregar_exemplos(app) == 0

        with sqlite3.connect(app.config["BANCO"]) as con:
            jogos = con.execute("SELECT titulo, categoria FROM jogos").fetchall()
        assert jogos == [("Teeworlds", "Ação")]

