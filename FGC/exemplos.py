# Carrega no FGC os jogos da pasta jogos_exemplo/ (não repete jogos já carregados).
# Capa de cada jogo: 1) imagem com o mesmo nome do .zip ao lado dele (ex.: teeworlds-0.7.5-win64.png);
# 2) senão, uma imagem de prévia encontrada dentro do .zip; 3) senão, a capa automática do site.
import os
import shutil
import sqlite3
import uuid

from werkzeug.security import generate_password_hash
from validacoes import validar_tamanho
from capas import capa_de_arquivo, extrair_capa

LUANTI = ("Luanti", "Plataforma de jogos de blocos para construir e explorar mundos. Jogo livre e gratuito.",
          "Aventura", "Perttu Ahola (celeron55) e comunidade Luanti")
CATALOGO = {  # início do nome do .zip -> (título, descrição, categoria, criador)
    "teeworlds": ("Teeworlds", "Jogo de tiro 2D multiplayer, rápido e divertido, com visual de desenho. Jogo livre e gratuito.",
                  "Ação", "Magnus Auvinen e equipe Teeworlds"),
    "openttd": ("OpenTTD", "Simulador de transporte: construa ferrovias, estradas e rotas e faça sua empresa crescer. Jogo livre e gratuito.",
                "Simulação", "Equipe OpenTTD"),
    "mindustry": ("Mindustry", "Fábrica e defesa em tempo real: construa linhas de produção, extraia recursos e proteja sua base. Jogo livre e gratuito.",
                  "Estratégia", "Anuken (Anuke) e comunidade Mindustry"),
    "unciv": ("Unciv", "Jogo de estratégia por turnos: construa uma civilização, pesquise tecnologias e conquiste o mundo. Código aberto.",
              "Estratégia", "yairm210 e comunidade Unciv"),
    "puzzles": ("Coleção de Puzzles", "Coleção de pequenos jogos de lógica para uma pessoa, ótimos para uma pausa rápida. Código aberto.",
                "Puzzle", "Simon Tatham e colaboradores"),
    "luanti": LUANTI,
    "minetest": LUANTI,
}


def escolher_capa(app, caminho_zip, pasta):
    """Devolve o nome da capa, ou '' quando não há imagem (o site usa a capa automática)."""
    base = os.path.splitext(os.path.basename(caminho_zip))[0]
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        ao_lado = os.path.join(pasta, base + ext)
        if os.path.exists(ao_lado):
            capa = capa_de_arquivo(ao_lado, app.config["CAPAS"])
            if capa:
                return capa
    return extrair_capa(caminho_zip, app.config["CAPAS"]) or ""


def carregar_exemplos(app):
    raiz = os.path.dirname(os.path.abspath(__file__))
    pasta = os.path.join(raiz, "jogos_exemplo")
    os.makedirs(pasta, exist_ok=True)
    con = sqlite3.connect(app.config["BANCO"])
    linha = con.execute("SELECT id FROM usuarios WHERE email = 'exemplos@fgc.local'").fetchone()
    if linha:
        usuario_id = linha[0]
    else:
        usuario_id = con.execute(
            "INSERT INTO usuarios (nome, email, senha_hash) VALUES (?, ?, ?)",
            ("Jogos de exemplo", "exemplos@fgc.local", generate_password_hash(uuid.uuid4().hex))).lastrowid
    novos = 0
    existentes = {
        row[0]: (row[1], row[2], row[3], row[4], row[5], row[6])
        for row in con.execute(
            "SELECT nome_original, id, capa, titulo, descricao, categoria, criador FROM jogos"
        ).fetchall()
    }
    for nome in sorted(os.listdir(pasta)):
        if not nome.lower().endswith(".zip"):
            continue
        dados = None
        for chave, valores in CATALOGO.items():
            if nome.lower().startswith(chave):
                dados = valores
        titulo, descricao, categoria, criador = dados or (nome[:-4], "Jogo de exemplo.", "Outros", None)
        caminho = os.path.join(pasta, nome)
        existente = existentes.get(nome)
        if existente:
            jogo_id, capa_atual, tit_at, desc_at, cat_at, cri_at = existente
            if dados and (tit_at, desc_at, cat_at, cri_at) != (titulo, descricao, categoria, criador):
                con.execute("UPDATE jogos SET titulo = ?, descricao = ?, categoria = ?, criador = ? WHERE id = ?",
                            (titulo, descricao, categoria, criador, jogo_id))
            if capa_atual is None or (capa_atual != "" and not capa_atual.startswith("up_")):  # capa antiga: refaz uma vez
                con.execute("UPDATE jogos SET capa = ? WHERE id = ?", (escolher_capa(app, caminho, pasta), jogo_id))
            continue
        tamanho = os.path.getsize(caminho)
        if not validar_tamanho(tamanho):
            print("Ignorado (vazio ou acima de 100 MB):", nome)
            continue
        salvo = uuid.uuid4().hex + ".zip"
        shutil.copy(caminho, os.path.join(app.config["UPLOADS"], salvo))
        con.execute(
            "INSERT INTO jogos (titulo, descricao, arquivo, nome_original, tamanho, usuario_id, capa, categoria, criador) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (titulo, descricao, salvo, nome, tamanho, usuario_id, escolher_capa(app, caminho, pasta), categoria, criador))
        novos += 1
        print("Carregado:", titulo)
    con.commit()
    con.close()
    return novos
