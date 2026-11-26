"""Testes unitários e de integração QA para o módulo biblioteca.py e rotas /biblioteca."""
import io
import os
import zipfile
import pytest
from biblioteca import (
    abrir_local_jogo,
    desinstalar_jogo,
    encontrar_executavel,
    extrair_zip_seguro,
    iniciar_jogo,
    instalar_jogo,
    validar_pasta_biblioteca,
)

EMAIL = "bib.qa@gmail.com"
SENHA = "Senha@123"


def criar_zip_disco(caminho, arquivos):
    with zipfile.ZipFile(caminho, "w") as z:
        for nome, dados in arquivos.items():
            z.writestr(nome, dados)
    return str(caminho)


class TestUnidadeBiblioteca:
    """Testes unitários de caixa-branca para extração segura, detecção de .exe e execução."""

    def test_validar_pasta_biblioteca(self, tmp_path):
        nova = tmp_path / "MeusJogosFGC"
        res = validar_pasta_biblioteca(str(nova))
        assert res == str(nova) and nova.is_dir()
        assert validar_pasta_biblioteca("") is None
        assert validar_pasta_biblioteca("   ") is None
        assert validar_pasta_biblioteca(None) is None

    def test_extrair_zip_seguro_bloqueia_zip_slip_path_traversal(self, tmp_path):
        zip_malicioso = tmp_path / "ataque.zip"
        with zipfile.ZipFile(zip_malicioso, "w") as z:
            z.writestr("../../fora_da_pasta.exe", b"malware")
        with pytest.raises(ValueError, match="Zip Slip"):
            extrair_zip_seguro(str(zip_malicioso), str(tmp_path / "destino"))

    def test_encontrar_executavel_prioriza_jogo_e_ignora_uninstaller(self, tmp_path):
        pasta = tmp_path / "jogo_extraido"
        pasta.mkdir()
        (pasta / "unins000.exe").write_bytes(b"x" * 5000)
        (pasta / "UnityCrashHandler64.exe").write_bytes(b"x" * 5000)
        (pasta / "Teeworlds.exe").write_bytes(b"x" * 1000)
        assert encontrar_executavel(str(pasta), "Teeworlds") == "Teeworlds.exe"

    def test_encontrar_executavel_fallback_html_e_bat(self, tmp_path):
        pasta_html = tmp_path / "jogo_web"
        pasta_html.mkdir()
        (pasta_html / "index.html").write_text("<html></html>")
        assert encontrar_executavel(str(pasta_html)) == "index.html"

        pasta_bat = tmp_path / "jogo_dos"
        pasta_bat.mkdir()
        (pasta_bat / "jogar.bat").write_text("@echo off")
        assert encontrar_executavel(str(pasta_bat)) == "jogar.bat"

        pasta_vazia = tmp_path / "vazia"
        pasta_vazia.mkdir()
        assert encontrar_executavel(str(pasta_vazia)) is None
        assert encontrar_executavel(str(tmp_path / "inexistente")) is None

    def test_instalar_iniciar_e_desinstalar_ciclo_completo(self, tmp_path):
        zip_path = criar_zip_disco(tmp_path / "pacote.zip", {
            "MeuJogo/MeuJogo.exe": b"MZ" + b"\x00" * 100,
            "MeuJogo/readme.txt": b"instrucoes",
        })
        bib_dir = tmp_path / "bib"
        pasta_inst, exe_rel = instalar_jogo(zip_path, str(bib_dir), 7, "MeuJogo")
        assert pasta_inst is not None and os.path.isdir(pasta_inst)
        assert exe_rel == os.path.join("MeuJogo", "MeuJogo.exe")

        # Reinstalar sobrepõe limpo
        pasta_inst, exe_rel = instalar_jogo(zip_path, str(bib_dir), 7, "MeuJogo")
        ok, msg = iniciar_jogo(pasta_inst, exe_rel, modo_teste=True)
        assert ok is True and "MeuJogo.exe" in msg

        # Abrir local do arquivo no explorador
        ok_loc, msg_loc = abrir_local_jogo(pasta_inst, exe_rel, modo_teste=True)
        assert ok_loc is True and "MeuJogo.exe" in msg_loc
        ok_loc_inex, _ = abrir_local_jogo(str(tmp_path / "pasta_inexistente"), None, modo_teste=True)
        assert ok_loc_inex is False

        # Bloqueio de path traversal no executável e arquivo removido
        ok_trav, _ = iniciar_jogo(pasta_inst, "../../cmd.exe", modo_teste=True)
        assert ok_trav is False
        ok_inex, _ = iniciar_jogo(pasta_inst, "nao_existe.exe", modo_teste=True)
        assert ok_inex is False

        assert desinstalar_jogo(pasta_inst) is True
        assert desinstalar_jogo(pasta_inst) is False
        ok_apagado, _ = iniciar_jogo(pasta_inst, exe_rel, modo_teste=True)
        assert ok_apagado is False
        assert instalar_jogo(str(tmp_path / "nao_existe.zip"), str(bib_dir), 99) == (None, None)


class TestIntegracaoRotasBiblioteca:
    """Testa o fluxo Web completo da Biblioteca: configurar pasta, instalar, jogar e desinstalar."""

    def test_fluxo_completo_biblioteca_web(self, cliente, tmp_path):
        cliente.post("/cadastro", data={"nome": "Gamer", "email": EMAIL, "senha": SENHA})
        cliente.post("/login", data={"email": EMAIL, "senha": SENHA})

        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("SuperGame.exe", b"MZ\x90\x00" * 20)
        buf.seek(0)
        cliente.post(
            "/publicar",
            data={"titulo": "Super Game", "categoria": "Ação", "arquivo": (buf, "super.zip")},
            content_type="multipart/form-data",
        )

        # 1. Configura pasta personalizada da biblioteca
        nova_pasta = tmp_path / "BibliotecaPersonalizada"
        r_pasta = cliente.post("/biblioteca/pasta", data={"pasta": str(nova_pasta)}, follow_redirects=True)
        assert b"Pasta da biblioteca atualizada" in r_pasta.data

        r_pasta_vazia = cliente.post("/biblioteca/pasta", data={"pasta": "   "}, follow_redirects=True)
        assert "inválido".encode() in r_pasta_vazia.data

        # 2. Tenta jogar ou abrir local antes de instalar
        r_nao_inst = cliente.post("/biblioteca/jogar/1", follow_redirects=True)
        assert "ainda não está instalado".encode() in r_nao_inst.data
        r_loc_nao_inst = cliente.post("/biblioteca/local/1", follow_redirects=True)
        assert "ainda não está instalado".encode() in r_loc_nao_inst.data

        # 3. Instala na biblioteca (descompacta automaticamente e detecta SuperGame.exe)
        r_inst = cliente.post("/biblioteca/instalar/1", follow_redirects=True)
        assert b"Jogo instalado na Biblioteca" in r_inst.data
        assert b"SuperGame.exe" in r_inst.data
        assert b"Jogar" in r_inst.data
        assert b"Abrir local do arquivo" in r_inst.data

        # 4. Verifica listagem em /biblioteca, clica em Jogar e em Abrir local do arquivo
        r_bib = cliente.get("/biblioteca")
        assert b"Super Game" in r_bib.data
        assert b"SuperGame.exe" in r_bib.data
        assert b"Abrir local do arquivo" in r_bib.data

        r_jogar = cliente.post("/biblioteca/jogar/1", follow_redirects=True)
        assert b"Jogo iniciado: SuperGame.exe" in r_jogar.data

        r_local = cliente.post("/biblioteca/local/1", follow_redirects=True)
        assert b"Local do arquivo aberto:" in r_local.data
        assert b"SuperGame.exe" in r_local.data

        # 5. Desinstala da biblioteca
        r_desinst = cliente.post("/biblioteca/desinstalar/1", follow_redirects=True)
        assert b"Jogo desinstalado da biblioteca local." in r_desinst.data
        assert b"Instalar na Biblioteca" in cliente.get("/jogo/1").data
        assert cliente.post("/biblioteca/instalar/999").status_code == 404

