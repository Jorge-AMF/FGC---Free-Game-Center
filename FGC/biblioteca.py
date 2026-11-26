"""Gerenciador da Biblioteca Local do FGC (estilo launcher Steam/Itch.io).

Permite escolher a pasta de instalação, extrair o .zip com segurança (proteção contra
Zip Slip / Path Traversal), localizar automaticamente o executável (.exe, .bat, .html)
e iniciar o jogo com um clique no botão 'Jogar'.
"""
import os
import shutil
import subprocess
import webbrowser
import zipfile

from rastro import rastro

# Nomes de executáveis que NÃO são o jogo principal (desinstaladores/redistribuíveis)
IGNORAR_EXE = ("unins", "crash", "setup", "vcredist", "dxsetup", "unitycrash")


def validar_pasta_biblioteca(caminho):
    """Garante que o caminho informado para a biblioteca é válido e gravável."""
    caminho = (caminho or "").strip()
    if not caminho:
        return None
    caminho_abs = os.path.abspath(caminho)
    try:
        os.makedirs(caminho_abs, exist_ok=True)
        return caminho_abs if os.path.isdir(caminho_abs) else None
    except OSError:
        return None


def extrair_zip_seguro(caminho_zip, pasta_destino):
    """Extrai o pacote .zip bloqueando ataques de Path Traversal (Zip Slip)."""
    os.makedirs(pasta_destino, exist_ok=True)
    destino_real = os.path.realpath(pasta_destino)
    with zipfile.ZipFile(caminho_zip, "r") as z:
        for membro in z.infolist():
            alvo_real = os.path.realpath(os.path.join(destino_real, membro.filename))
            if not (alvo_real == destino_real or alvo_real.startswith(destino_real + os.sep)):
                raise ValueError(f"Caminho inseguro bloqueado no ZIP (Zip Slip): {membro.filename}")
        z.extractall(destino_real)
    return destino_real


def encontrar_executavel(pasta_jogo, titulo_jogo=""):
    """Procura o arquivo principal do jogo (.exe, .bat ou index.html) dentro da pasta extraída."""
    if not os.path.isdir(pasta_jogo):
        return None

    candidatos_exe = []
    candidatos_html = []
    candidatos_bat = []
    palavras_titulo = [p.lower() for p in (titulo_jogo or "").split() if len(p) > 2]

    for raiz, _, arquivos in os.walk(pasta_jogo):
        profundidade = os.path.relpath(raiz, pasta_jogo).count(os.sep)
        for arq in arquivos:
            nome_low = arq.lower()
            caminho_completo = os.path.join(raiz, arq)
            relativo = os.path.relpath(caminho_completo, pasta_jogo)

            if nome_low.endswith(".exe"):
                if any(ign in nome_low for ign in IGNORAR_EXE):
                    continue
                bonus_titulo = sum(1 for p in palavras_titulo if p in nome_low)
                tamanho = os.path.getsize(caminho_completo)
                # Prioriza: menor profundidade, nome parecido com o título e maior tamanho binário
                candidatos_exe.append((-profundidade, bonus_titulo, tamanho, relativo))
            elif nome_low in ("index.html", "game.html", "jogo.html") or nome_low.endswith(".html"):
                eh_index = 1 if nome_low == "index.html" else 0
                candidatos_html.append((-profundidade, eh_index, relativo))
            elif nome_low.endswith((".bat", ".cmd")):
                candidatos_bat.append((-profundidade, relativo))

    if candidatos_exe:
        candidatos_exe.sort(reverse=True)
        return candidatos_exe[0][3]
    if candidatos_html:
        candidatos_html.sort(reverse=True)
        return candidatos_html[0][2]
    if candidatos_bat:
        candidatos_bat.sort(reverse=True)
        return candidatos_bat[0][1]
    return None


def instalar_jogo(caminho_zip, pasta_biblioteca, jogo_id, titulo_jogo=""):
    """Descompacta o jogo na pasta da biblioteca e retorna (pasta_instalada, executavel_relativo)."""
    if not os.path.isfile(caminho_zip):
        return None, None
    pasta_jogo = os.path.join(pasta_biblioteca, f"jogo_{jogo_id}")
    if os.path.isdir(pasta_jogo):
        shutil.rmtree(pasta_jogo, ignore_errors=True)
    extrair_zip_seguro(caminho_zip, pasta_jogo)
    exe_rel = encontrar_executavel(pasta_jogo, titulo_jogo)
    rastro("biblioteca: jogo %d extraido em '%s' (executavel: %s)" % (jogo_id, pasta_jogo, exe_rel or "nenhum"))
    return pasta_jogo, exe_rel


def iniciar_jogo(pasta_instalada, executavel_rel=None, modo_teste=False):
    """Inicia o executável do jogo (.exe/.bat via subprocess ou .html no navegador)."""
    if not pasta_instalada or not os.path.isdir(pasta_instalada):
        return False, "Pasta do jogo não encontrada. Reinstale o jogo na biblioteca."

    if not executavel_rel:
        executavel_rel = encontrar_executavel(pasta_instalada)

    if not executavel_rel:
        if not modo_teste and os.name == "nt":
            os.startfile(pasta_instalada)
        return True, "Pasta do jogo aberta (nenhum arquivo .exe ou .html direto foi identificado)."

    caminho_alvo = os.path.realpath(os.path.join(pasta_instalada, executavel_rel))
    pasta_real = os.path.realpath(pasta_instalada)
    if not (caminho_alvo == pasta_real or caminho_alvo.startswith(pasta_real + os.sep)):
        return False, "Executável inválido fora da pasta do jogo."

    if not os.path.isfile(caminho_alvo):
        return False, "O arquivo executável do jogo não foi encontrado no disco."

    rastro("biblioteca: iniciando jogo '%s'" % caminho_alvo)
    if modo_teste:
        return True, f"Jogo iniciado: {os.path.basename(caminho_alvo)}"

    if caminho_alvo.lower().endswith(".html"):
        webbrowser.open(f"file:///{caminho_alvo.replace(os.sep, '/')}")
    else:
        subprocess.Popen([caminho_alvo], cwd=os.path.dirname(caminho_alvo))
    return True, f"Jogo iniciado ({os.path.basename(caminho_alvo)})!"


def desinstalar_jogo(pasta_instalada):
    """Remove os arquivos descompactados do jogo da biblioteca local."""
    if pasta_instalada and os.path.isdir(pasta_instalada):
        shutil.rmtree(pasta_instalada, ignore_errors=True)
        return True
    return False


def abrir_local_jogo(pasta_instalada, executavel_rel=None, modo_teste=False):
    """Abre o Gerenciador de Arquivos (Windows Explorer) exatamente onde o jogo está instalado."""
    if not pasta_instalada or not os.path.isdir(pasta_instalada):
        return False, "Pasta do jogo não encontrada no disco."

    pasta_real = os.path.realpath(pasta_instalada)
    caminho_alvo = None
    if executavel_rel:
        candidato = os.path.realpath(os.path.join(pasta_real, executavel_rel))
        if (candidato == pasta_real or candidato.startswith(pasta_real + os.sep)) and os.path.isfile(candidato):
            caminho_alvo = candidato

    rastro("biblioteca: abrindo local do arquivo '%s'" % (caminho_alvo or pasta_real))
    if modo_teste:
        return True, f"Local do arquivo aberto: {caminho_alvo or pasta_real}"

    if os.name == "nt":
        if caminho_alvo:
            subprocess.Popen(["explorer", f"/select,{caminho_alvo}"])
        else:
            os.startfile(pasta_real)
    elif os.name == "posix":
        subprocess.Popen(["xdg-open", os.path.dirname(caminho_alvo) if caminho_alvo else pasta_real])
    return True, "Local do arquivo aberto no explorador!"


