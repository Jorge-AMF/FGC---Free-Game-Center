"""Capas dos jogos: usa uma imagem do próprio jogo (PNG, JPG ou WEBP até 4 MB).
Só lê imagens; nunca executa nada do que está no .zip."""
import os
import uuid
import zipfile

LIMITE_IMAGEM = 4 * 1024 * 1024
PALAVRAS = ("cover", "capa", "screenshot", "preview", "banner", "thumb", "logo", "icon")


def _tipo(dados):
    if dados.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if dados.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if dados.startswith(b"RIFF") and dados[8:12] == b"WEBP":
        return ".webp"
    return None


def salvar_imagem(dados, pasta_destino):
    """Confere se os bytes são mesmo uma imagem e guarda como capa. Devolve o nome do arquivo ou None."""
    ext = _tipo(dados)
    if not ext or len(dados) > LIMITE_IMAGEM:
        return None
    os.makedirs(pasta_destino, exist_ok=True)
    arquivo = "up_" + uuid.uuid4().hex + ext
    with open(os.path.join(pasta_destino, arquivo), "wb") as saida:
        saida.write(dados)
    return arquivo


def capa_de_arquivo(caminho_imagem, pasta_destino):
    try:
        with open(caminho_imagem, "rb") as f:
            return salvar_imagem(f.read(LIMITE_IMAGEM + 1), pasta_destino)
    except OSError:
        return None


def extrair_capa(caminho_zip, pasta_destino):
    """Procura uma imagem de prévia dentro do .zip (nomes como capa, cover, screenshot têm prioridade)."""
    try:
        with zipfile.ZipFile(caminho_zip) as z:
            candidatos = []
            for info in z.infolist()[:2000]:
                nome = info.filename.lower()
                if info.is_dir() or info.flag_bits & 0x1 or not nome.endswith((".png", ".jpg", ".jpeg", ".webp")):
                    continue
                if not 0 < info.file_size <= LIMITE_IMAGEM:
                    continue
                candidatos.append((sum(p in nome for p in PALAVRAS), info.file_size, info))
            for _, _, info in sorted(candidatos, key=lambda c: (c[0], c[1]), reverse=True):
                with z.open(info) as f:
                    cabecalho = f.read(12)
                    if not _tipo(cabecalho):
                        continue
                    arquivo = salvar_imagem(cabecalho + f.read(LIMITE_IMAGEM + 1 - len(cabecalho)), pasta_destino)
                if arquivo:
                    return arquivo
    except (zipfile.BadZipFile, OSError, RuntimeError, ValueError):
        pass
    return None
