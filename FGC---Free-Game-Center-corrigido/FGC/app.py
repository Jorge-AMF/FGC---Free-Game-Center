import os
import sys
import sqlite3
import hashlib
import time
import threading
import uuid
import webbrowser

# Garante que o Python ache os arquivos desta pasta, inclusive no Python portátil.
PASTA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PASTA)

from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash, send_from_directory, abort, g, jsonify)
from werkzeug.security import generate_password_hash, check_password_hash
from validacoes import (LIMITE_BYTES, validar_senha, validar_extensao,
                        validar_tamanho, validar_titulo, CATEGORIAS, validar_categoria,
                        validar_email, validar_nota, validar_conteudo_zip)
from rastro import rastro
from capas import extrair_capa
from biblioteca import (validar_pasta_biblioteca, instalar_jogo,
                        iniciar_jogo, desinstalar_jogo, abrir_local_jogo)


def criar_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY="fgc-chave-de-estudo",
        BANCO=os.path.join(PASTA, "fgc.db"),
        UPLOADS=os.path.join(PASTA, "uploads"),
        CAPAS=os.path.join(PASTA, "static", "capas"),
        BIBLIOTECA=os.path.join(PASTA, "biblioteca_jogos"),
        MAX_CONTENT_LENGTH=LIMITE_BYTES + 5 * 1024 * 1024,  # margem para o formulário
        SEND_FILE_MAX_AGE_DEFAULT=3600,  # cache de 1h para fontes, CSS e capas estáticas
    )
    if config:
        app.config.update(config)
    os.makedirs(app.config["UPLOADS"], exist_ok=True)

    # gera um número fixo a partir do título (usado nas capas automáticas, para cada jogo ter a sua)
    app.jinja_env.filters["semente"] = lambda t: int(hashlib.md5(str(t).encode("utf-8")).hexdigest()[:8], 16)

    @app.before_request
    def rastrear_requisicao():
        g.inicio = time.perf_counter()
        if not request.path.startswith("/static"):
            rastro("requisicao: %s %s" % (request.method, request.path))

    @app.after_request
    def tempo_resposta(resposta):
        resposta.headers.setdefault("X-Content-Type-Options", "nosniff")
        resposta.headers.setdefault("X-Frame-Options", "DENY")
        resposta.headers.setdefault("Referrer-Policy", "same-origin")
        if not request.path.startswith("/static") and "inicio" in g:
            rastro("resposta %s em %.0f ms" % (resposta.status_code, (time.perf_counter() - g.inicio) * 1000))
        return resposta

    def db():
        """Abre a conexão com o banco SQLite (uma por requisição)."""
        if "db" not in g:
            g.db = sqlite3.connect(app.config["BANCO"])
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA journal_mode=WAL")
            g.db.execute("PRAGMA synchronous=NORMAL")
            g.db.execute("PRAGMA foreign_keys=ON")
        return g.db

    @app.teardown_appcontext
    def fechar_db(_):
        conexao = g.pop("db", None)
        if conexao:
            conexao.close()

    with app.app_context():  # cria as tabelas e índices de performance se ainda não existirem
        db().executescript("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                senha_hash TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS jogos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descricao TEXT,
                arquivo TEXT NOT NULL,
                nome_original TEXT NOT NULL,
                tamanho INTEGER NOT NULL,
                usuario_id INTEGER NOT NULL REFERENCES usuarios(id));
        """)
        colunas = [c["name"] for c in db().execute("PRAGMA table_info(jogos)")]
        for coluna in ("capa", "categoria", "criador", "sha256"):  # bancos antigos ganham as colunas novas
            if coluna not in colunas:
                db().execute("ALTER TABLE jogos ADD COLUMN %s TEXT" % coluna)
        if "downloads" not in colunas:
            db().execute("ALTER TABLE jogos ADD COLUMN downloads INTEGER NOT NULL DEFAULT 0")
        db().executescript("""
            CREATE TABLE IF NOT EXISTS avaliacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                jogo_id INTEGER NOT NULL REFERENCES jogos(id) ON DELETE CASCADE,
                usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
                nota INTEGER NOT NULL CHECK(nota BETWEEN 1 AND 5),
                UNIQUE(jogo_id, usuario_id));
            CREATE INDEX IF NOT EXISTS idx_jogos_categoria_id ON jogos(categoria, id DESC);
            CREATE INDEX IF NOT EXISTS idx_jogos_usuario_id ON jogos(usuario_id, id DESC);
            CREATE INDEX IF NOT EXISTS idx_avaliacoes_jogo_id ON avaliacoes(jogo_id);
            CREATE TABLE IF NOT EXISTS config_sistema (
                chave TEXT PRIMARY KEY,
                valor TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS biblioteca (
                jogo_id INTEGER PRIMARY KEY REFERENCES jogos(id) ON DELETE CASCADE,
                pasta_instalada TEXT NOT NULL,
                executavel TEXT);
        """)
        db().execute("UPDATE jogos SET categoria = 'Outros' WHERE categoria IS NULL")
        db().commit()

    def obter_pasta_biblioteca():
        linha = db().execute("SELECT valor FROM config_sistema WHERE chave = 'pasta_biblioteca'").fetchone()
        pasta = linha["valor"] if linha else app.config["BIBLIOTECA"]
        os.makedirs(pasta, exist_ok=True)
        return pasta

    def buscar_jogo(id):
        return db().execute(
            "SELECT j.*, u.nome AS autor, "
            "COALESCE((SELECT ROUND(AVG(nota), 1) FROM avaliacoes WHERE jogo_id = j.id), 0) AS media_nota, "
            "(SELECT COUNT(*) FROM avaliacoes WHERE jogo_id = j.id) AS total_votos "
            "FROM jogos j JOIN usuarios u ON u.id = j.usuario_id WHERE j.id = ?", (id,)).fetchone()

    # RF04 - listar e buscar jogos (por título e por categoria)
    @app.route("/")
    def index():
        q = request.args.get("q", "").strip()
        categoria = request.args.get("categoria", "")
        sql = ("SELECT j.*, u.nome AS autor, "
               "COALESCE((SELECT ROUND(AVG(nota), 1) FROM avaliacoes WHERE jogo_id = j.id), 0) AS media_nota, "
               "(SELECT COUNT(*) FROM avaliacoes WHERE jogo_id = j.id) AS total_votos "
               "FROM jogos j JOIN usuarios u ON u.id = j.usuario_id")
        condicoes, args = [], []
        if q:
            condicoes.append("j.titulo LIKE ?")
            args.append(f"%{q}%")
        if categoria in CATEGORIAS:
            condicoes.append("j.categoria = ?")
            args.append(categoria)
        else:
            categoria = ""
        if condicoes:
            sql += " WHERE " + " AND ".join(condicoes)
        jogos = db().execute(sql + " ORDER BY j.id DESC", args).fetchall()
        return render_template("index.html", jogos=jogos, q=q, categoria=categoria,
                               categorias=CATEGORIAS, destaques=jogos[:5] if not q else [])

    # RF01 - cadastro
    @app.route("/cadastro", methods=["GET", "POST"])
    def cadastro():
        if request.method == "POST":
            nome = request.form.get("nome", "").strip()
            email = request.form.get("email", "").strip().lower()
            senha = request.form.get("senha", "")
            if not nome:
                flash("Informe o seu nome.", "erro")
            elif not validar_email(email):
                flash("Use um e-mail válido de um destes provedores: Gmail, Outlook, Hotmail, iCloud, Proton ou Tuta.", "erro")
            elif not validar_senha(senha):
                flash("A senha deve ter no mínimo 8 caracteres, com letra maiúscula, minúscula, número e caractere especial.", "erro")
            elif db().execute("SELECT 1 FROM usuarios WHERE email = ?", (email,)).fetchone():
                rastro("cadastro: e-mail ja existe no banco -> recusado")
                flash("E-mail já cadastrado.", "erro")
            else:
                db().execute(
                    "INSERT INTO usuarios (nome, email, senha_hash) VALUES (?, ?, ?)",
                    (nome, email, generate_password_hash(senha)))  # senha protegida (hash)
                db().commit()
                rastro("cadastro: senha virou hash e a conta foi gravada na tabela usuarios")
                flash("Conta criada! Faça login.", "ok")
                return redirect(url_for("login"))
        return render_template("cadastro.html")

    # RF02 - login
    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            senha = request.form.get("senha", "")
            usuario = db().execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
            senha_ok = bool(usuario) and check_password_hash(usuario["senha_hash"], senha)
            rastro("login: usuario existe? %s; senha confere com o hash guardado? %s" % ("sim" if usuario else "nao", "sim" if senha_ok else "nao"))
            if senha_ok:
                session["usuario_id"] = usuario["id"]
                session["usuario_nome"] = usuario["nome"]
                return redirect(url_for("index"))
            flash("E-mail ou senha incorretos.", "erro")
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("index"))

    # RF03 - publicar jogo (RN03, RN04, RN05, RN06)
    @app.route("/publicar", methods=["GET", "POST"])
    def publicar():
        if "usuario_id" not in session:  # RN06: só logado publica
            flash("Faça login para publicar um jogo.", "erro")
            return redirect(url_for("login"))
        if request.method == "POST":
            titulo = request.form.get("titulo", "").strip()
            descricao = request.form.get("descricao", "").strip()
            arquivo = request.files.get("arquivo")
            if not validar_titulo(titulo):
                flash("O título é obrigatório.", "erro")
            elif not arquivo or not arquivo.filename:
                flash("Escolha um arquivo .zip.", "erro")
            elif not validar_extensao(arquivo.filename):
                flash("Arquivo recusado: só são aceitos arquivos .zip.", "erro")
            else:
                arquivo.stream.seek(0, os.SEEK_END)  # mede o tamanho do arquivo
                tamanho = arquivo.stream.tell()
                arquivo.stream.seek(0)
                rastro("publicar: arquivo medido em %d bytes" % tamanho)
                if not validar_tamanho(tamanho):
                    flash("Tamanho inválido: o arquivo deve ter no máximo 100 MB.", "erro")
                elif not validar_conteudo_zip(arquivo.stream):
                    flash("Arquivo inválido ou corrompido: o conteúdo não é um pacote .zip válido.", "erro")
                else:
                    nome_salvo = uuid.uuid4().hex + ".zip"
                    caminho = os.path.join(app.config["UPLOADS"], nome_salvo)
                    arquivo.save(caminho)
                    with open(caminho, "rb") as f_hash:
                        sha256 = hashlib.file_digest(f_hash, "sha256").hexdigest()
                    capa = extrair_capa(caminho, app.config["CAPAS"])
                    rastro("publicar: arquivo salvo (sha256=%s...); capa tirada do zip: %s" % (sha256[:12], capa or "nenhuma (usa capa automatica)"))
                    cursor = db().execute(
                        "INSERT INTO jogos (titulo, descricao, arquivo, nome_original, tamanho, usuario_id, categoria, capa, sha256) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (titulo, descricao, nome_salvo, arquivo.filename, tamanho, session["usuario_id"],
                         validar_categoria(request.form.get("categoria")), capa, sha256))
                    db().commit()
                    flash("Jogo publicado!", "ok")
                    return redirect(url_for("jogo", id=cursor.lastrowid))
        return render_template("publicar.html", categorias=CATEGORIAS)

    @app.route("/jogo/<int:id>")
    def jogo(id):
        j = buscar_jogo(id)
        if not j:
            abort(404)
        minha_nota = None
        if "usuario_id" in session:
            voto = db().execute(
                "SELECT nota FROM avaliacoes WHERE jogo_id = ? AND usuario_id = ?",
                (id, session["usuario_id"])
            ).fetchone()
            if voto:
                minha_nota = voto["nota"]
        instalado = db().execute("SELECT * FROM biblioteca WHERE jogo_id = ?", (id,)).fetchone()
        if instalado and not os.path.isdir(instalado["pasta_instalada"]):
            db().execute("DELETE FROM biblioteca WHERE jogo_id = ?", (id,))
            db().commit()
            instalado = None
        return render_template("jogo.html", j=j, minha_nota=minha_nota, instalado=instalado)

    @app.route("/jogo/<int:id>/avaliar", methods=["POST"])
    def avaliar(id):
        if "usuario_id" not in session:
            flash("Faça login para avaliar um jogo.", "erro")
            return redirect(url_for("login"))
        if not buscar_jogo(id):
            abort(404)
        nota_str = request.form.get("nota", "")
        if not validar_nota(nota_str):
            flash("Escolha uma nota válida de 1 a 5 estrelas.", "erro")
            return redirect(url_for("jogo", id=id))
        nota = int(nota_str)
        db().execute(
            "INSERT INTO avaliacoes (jogo_id, usuario_id, nota) VALUES (?, ?, ?) "
            "ON CONFLICT(jogo_id, usuario_id) DO UPDATE SET nota = excluded.nota",
            (id, session["usuario_id"], nota)
        )
        db().commit()
        rastro("avaliar: jogo id %d recebeu nota %d do usuario %d" % (id, nota, session["usuario_id"]))
        flash("Avaliação registrada!", "ok")
        return redirect(url_for("jogo", id=id))

    @app.route("/jogo/<int:id>/editar", methods=["GET", "POST"])
    def editar(id):
        if "usuario_id" not in session:
            flash("Faça login para editar o seu jogo.", "erro")
            return redirect(url_for("login"))
        j = db().execute(
            "SELECT * FROM jogos WHERE id = ? AND usuario_id = ?",
            (id, session["usuario_id"])
        ).fetchone()
        if not j:
            abort(404)
        if request.method == "POST":
            titulo = request.form.get("titulo", "").strip()
            descricao = request.form.get("descricao", "").strip()
            categoria = validar_categoria(request.form.get("categoria"))
            if not validar_titulo(titulo):
                flash("O título é obrigatório.", "erro")
            else:
                db().execute(
                    "UPDATE jogos SET titulo = ?, descricao = ?, categoria = ? WHERE id = ?",
                    (titulo, descricao, categoria, id)
                )
                db().commit()
                rastro("editar: jogo id %d atualizado" % id)
                flash("Dados do jogo atualizados!", "ok")
                return redirect(url_for("perfil"))
        return render_template("editar.html", j=j, categorias=CATEGORIAS)

    # RF05 - baixar jogo (incrementa contador de downloads)
    @app.route("/baixar/<int:id>")
    def baixar(id):
        j = buscar_jogo(id)
        if not j:
            abort(404)
        db().execute("UPDATE jogos SET downloads = COALESCE(downloads, 0) + 1 WHERE id = ?", (id,))
        db().commit()
        rastro("baixar: entregando o arquivo '%s' (jogo id %d)" % (j["nome_original"], id))
        return send_from_directory(app.config["UPLOADS"], j["arquivo"],
                                   as_attachment=True, download_name=j["nome_original"])

    @app.route("/health")
    def health():
        total_jogos = db().execute("SELECT COUNT(*) FROM jogos").fetchone()[0]
        return jsonify({"status": "ok", "banco": "conectado", "jogos": total_jogos}), 200

    # Perfil: dados do cadastro e jogos publicados, com botão para retirar
    @app.route("/perfil")
    def perfil():
        if "usuario_id" not in session:
            flash("Faça login para ver o seu perfil.", "erro")
            return redirect(url_for("login"))
        usuario = db().execute("SELECT nome, email FROM usuarios WHERE id = ?", (session["usuario_id"],)).fetchone()
        jogos = db().execute("SELECT * FROM jogos WHERE usuario_id = ? ORDER BY id DESC", (session["usuario_id"],)).fetchall()
        return render_template("perfil.html", usuario=usuario, jogos=jogos)

    @app.route("/jogo/<int:id>/retirar", methods=["POST"])
    def retirar(id):
        if "usuario_id" not in session:
            return redirect(url_for("login"))
        j = db().execute("SELECT * FROM jogos WHERE id = ? AND usuario_id = ?", (id, session["usuario_id"])).fetchone()
        if not j:
            abort(404)  # não existe ou não é do usuário logado
        capa = j["capa"] if (j["capa"] or "").startswith("up_") else None
        for pasta, nome in ((app.config["UPLOADS"], j["arquivo"]), (app.config["CAPAS"], capa)):
            if nome:
                try:
                    os.remove(os.path.join(pasta, nome))
                except OSError:
                    pass
        inst = db().execute("SELECT pasta_instalada FROM biblioteca WHERE jogo_id = ?", (id,)).fetchone()
        if inst:
            desinstalar_jogo(inst["pasta_instalada"])
            db().execute("DELETE FROM biblioteca WHERE jogo_id = ?", (id,))
        db().execute("DELETE FROM jogos WHERE id = ?", (id,))
        db().commit()
        rastro("retirar: jogo id %d apagado do banco e dos arquivos" % id)
        flash("Jogo retirado do FGC.", "ok")
        return redirect(url_for("perfil"))

    def exige_login():
        """BUG-001: as rotas da biblioteca só funcionam com usuário logado."""
        if "usuario_id" not in session:
            flash("Faça login para usar a biblioteca.", "erro")
            return redirect(url_for("login"))
        return None

    # Biblioteca Local (instalar, escolher pasta, jogar com 1 clique e desinstalar)
    @app.route("/biblioteca")
    def biblioteca():
        negado = exige_login()
        if negado:
            return negado
        pasta_atual = obter_pasta_biblioteca()
        itens = db().execute(
            "SELECT j.*, u.nome AS autor, b.pasta_instalada, b.executavel "
            "FROM biblioteca b JOIN jogos j ON j.id = b.jogo_id "
            "JOIN usuarios u ON u.id = j.usuario_id ORDER BY j.titulo ASC"
        ).fetchall()
        jogos_instalados = [item for item in itens if os.path.isdir(item["pasta_instalada"])]
        return render_template("biblioteca.html", jogos=jogos_instalados, pasta_biblioteca=pasta_atual)

    @app.route("/biblioteca/pasta", methods=["POST"])
    def configurar_pasta_biblioteca():
        negado = exige_login()
        if negado:
            return negado
        nova_pasta = validar_pasta_biblioteca(request.form.get("pasta", ""))
        if not nova_pasta:
            flash("Caminho de pasta inválido ou sem permissão de escrita.", "erro")
        else:
            db().execute(
                "INSERT INTO config_sistema (chave, valor) VALUES ('pasta_biblioteca', ?) "
                "ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor",
                (nova_pasta,)
            )
            db().commit()
            rastro("biblioteca: pasta alterada para '%s'" % nova_pasta)
            flash(f"Pasta da biblioteca atualizada para: {nova_pasta}", "ok")
        return redirect(url_for("biblioteca"))

    @app.route("/biblioteca/instalar/<int:id>", methods=["POST"])
    def instalar_na_biblioteca(id):
        negado = exige_login()
        if negado:
            return negado
        j = buscar_jogo(id)
        if not j:
            abort(404)
        caminho_zip = os.path.join(app.config["UPLOADS"], j["arquivo"])
        pasta_destino = obter_pasta_biblioteca()
        try:
            pasta_jogo, exe_rel = instalar_jogo(caminho_zip, pasta_destino, id, j["titulo"])
        except (ValueError, OSError) as erro:
            flash(f"Não foi possível instalar o jogo: {erro}", "erro")
            return redirect(url_for("jogo", id=id))
        if not pasta_jogo:
            flash("Arquivo .zip do jogo não encontrado no servidor.", "erro")
            return redirect(url_for("jogo", id=id))
        db().execute("UPDATE jogos SET downloads = COALESCE(downloads, 0) + 1 WHERE id = ?", (id,))
        db().execute(
            "INSERT INTO biblioteca (jogo_id, pasta_instalada, executavel) VALUES (?, ?, ?) "
            "ON CONFLICT(jogo_id) DO UPDATE SET pasta_instalada = excluded.pasta_instalada, executavel = excluded.executavel",
            (id, pasta_jogo, exe_rel)
        )
        db().commit()
        detalhe_exe = f" (executável pronto: {exe_rel})" if exe_rel else ""
        flash(f"Jogo instalado na Biblioteca{detalhe_exe}! Clique em Jogar.", "ok")
        return redirect(request.form.get("origem") or url_for("jogo", id=id))

    @app.route("/biblioteca/jogar/<int:id>", methods=["POST"])
    def jogar_da_biblioteca(id):
        negado = exige_login()
        if negado:
            return negado
        inst = db().execute("SELECT * FROM biblioteca WHERE jogo_id = ?", (id,)).fetchone()
        if not inst:
            flash("Este jogo ainda não está instalado na sua biblioteca.", "erro")
            return redirect(url_for("jogo", id=id))
        ok, msg = iniciar_jogo(
            inst["pasta_instalada"],
            inst["executavel"],
            modo_teste=bool(app.config.get("TESTING"))
        )
        flash(msg, "ok" if ok else "erro")
        return redirect(request.form.get("origem") or url_for("jogo", id=id))

    @app.route("/biblioteca/local/<int:id>", methods=["POST"])
    def abrir_local_da_biblioteca(id):
        negado = exige_login()
        if negado:
            return negado
        inst = db().execute("SELECT * FROM biblioteca WHERE jogo_id = ?", (id,)).fetchone()
        if not inst:
            flash("Este jogo ainda não está instalado na sua biblioteca.", "erro")
            return redirect(url_for("jogo", id=id))
        ok, msg = abrir_local_jogo(
            inst["pasta_instalada"],
            inst["executavel"],
            modo_teste=bool(app.config.get("TESTING"))
        )
        flash(msg, "ok" if ok else "erro")
        return redirect(request.form.get("origem") or url_for("jogo", id=id))

    @app.route("/biblioteca/desinstalar/<int:id>", methods=["POST"])
    def desinstalar_da_biblioteca(id):
        negado = exige_login()
        if negado:
            return negado
        inst = db().execute("SELECT * FROM biblioteca WHERE jogo_id = ?", (id,)).fetchone()
        if inst:
            desinstalar_jogo(inst["pasta_instalada"])
            db().execute("DELETE FROM biblioteca WHERE jogo_id = ?", (id,))
            db().commit()
            rastro("biblioteca: jogo %d desinstalado" % id)
            flash("Jogo desinstalado da biblioteca local.", "ok")
        return redirect(request.form.get("origem") or url_for("biblioteca"))

    @app.errorhandler(404)
    def nao_encontrado(_):
        return render_template("erro.html", mensagem="Jogo ou página não encontrada."), 404

    @app.errorhandler(413)
    def grande_demais(_):
        return render_template("erro.html", mensagem="O arquivo enviado é grande demais."), 413

    return app


if __name__ == "__main__":
    app = criar_app()
    from exemplos import carregar_exemplos
    carregar_exemplos(app)  # copia jogos novos de jogos_exemplo/ (rápido quando não há nada novo)
    host = os.environ.get("FGC_HOST", "127.0.0.1")
    porta = int(os.environ.get("FGC_PORT", "5000"))
    endereco = f"http://127.0.0.1:{porta}"
    if os.environ.get("FGC_SEM_NAVEGADOR") != "1":  # o FGC.exe e o Docker definem FGC_SEM_NAVEGADOR=1
        threading.Timer(1.5, lambda: webbrowser.open(endereco)).start()
    app.run(host=host, port=porta)
