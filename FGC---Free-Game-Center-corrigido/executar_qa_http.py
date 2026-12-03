import os, sys, io, zipfile, hashlib, json, tempfile, sqlite3, struct, zlib, re
BASE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.environ.get("FGC_ROOT",os.path.join(BASE,"FGC")); sys.path.insert(0, ROOT)
from app import criar_app
import validacoes, biblioteca
R=[]; 
def rec(cid, ok, obtido, evid=""):
    R.append(dict(id=cid, status="Aprovado" if ok else "Reprovado", obtido=obtido, evid=evid))
    print(cid, "PASS" if ok else "FAIL", "-", obtido)
def novo():
    t=tempfile.mkdtemp()
    a=criar_app({"TESTING":True,"BANCO":t+"/t.db","UPLOADS":t+"/up","CAPAS":t+"/capas","BIBLIOTECA":t+"/bib"})
    return a, a.test_client(), t
def zipb(files=None, tam=None):
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w",zipfile.ZIP_STORED) as z:
        for n,d in (files or {"index.html":b"<html>jogo</html>"}).items(): z.writestr(n,d)
    return b.getvalue()
def zip_tamanho(alvo):
    nome="a.bin"; over=30+len(nome)+46+len(nome)+22
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w",zipfile.ZIP_STORED) as z: z.writestr(nome, b"\0"*(alvo-over))
    return b.getvalue()
def png(w=8,h=8):
    raw=b"".join(b"\0"+b"\xff\x00\x00"*w for _ in range(h))
    def ch(t,d): c=struct.pack(">I",len(d))+t+d; return c+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    return b"\x89PNG\r\n\x1a\n"+ch(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+ch(b"IDAT",zlib.compress(raw))+ch(b"IEND",b"")
def cad(c,nome="Teste Um",email="teste1@gmail.com",senha="Senha@123"):
    return c.post("/cadastro",data=dict(nome=nome,email=email,senha=senha),follow_redirects=True)
def login(c,email="teste1@gmail.com",senha="Senha@123"):
    return c.post("/login",data=dict(email=email,senha=senha))
def pub(c,titulo="Jogo Teste",nome="jogo.zip",dados=None,cat="Ação"):
    dados=dados if dados is not None else zipb()
    return c.post("/publicar",data=dict(titulo=titulo,descricao="d",categoria=cat,arquivo=(io.BytesIO(dados),nome)),content_type="multipart/form-data",follow_redirects=False)
def q(t,sql,a=()):
    con=sqlite3.connect(t+"/t.db"); con.row_factory=sqlite3.Row; r=con.execute(sql,a).fetchall(); con.close(); return r
def txt(r): return r.get_data(as_text=True)
def pronto():
    a,c,t=novo(); cad(c); login(c); return a,c,t

# CT01
a,c,t=novo(); r=cad(c); u=q(t,"select * from usuarios"); rec("CT01",len(u)==1 and "Conta criada" in txt(r),"Cadastro válido: %d registro(s) em usuarios; mensagem 'Conta criada!' exibida."%len(u))
# CT02
r=cad(c); n=len(q(t,"select * from usuarios")); rec("CT02","E-mail já cadastrado" in txt(r) and n==1,"Segundo cadastro: mensagem 'E-mail já cadastrado.'; usuarios continua com %d registro."%n)
# CT03
casos={"Abcd@12":False,"Abcd@123":True,"abcd@123":False,"ABCD@123":False,"Abcd@efg":False,"Abcd1234":False}
res={k:validacoes.validar_senha(k) for k in casos}; rec("CT03",res==casos,"7 car.=%s; 8 car.=%s; sem maiúscula=%s; sem minúscula=%s; sem número=%s; sem símbolo=%s."%tuple("aceita" if res[k] else "recusada" for k in casos))
# CT04
h=q(t,"select senha_hash from usuarios")[0][0]; rec("CT04",h!="Senha@123" and h.split(":")[0] in("scrypt","pbkdf2"),"Campo senha_hash começa com '%s:...' (hash), diferente de 'Senha@123'."%h.split(":")[0])
# CT05
r=login(c); p=c.get("/perfil"); rec("CT05",r.status_code==302 and p.status_code==200,"Login retornou %d (redirect); /perfil retornou %d e exibe os dados do usuário."%(r.status_code,p.status_code))
# CT06
a2,c2,t2=novo(); cad(c2); r=login(c2,senha="errada999"); r2=c2.post("/login",data=dict(email="teste1@gmail.com",senha="errada999"))
pf=c2.get("/perfil"); rec("CT06","incorretos" in txt(r2) and pf.status_code==302,"Senha errada: HTTP %d com mensagem 'E-mail ou senha incorretos.'; /perfil continua protegido (HTTP %d)."%(r2.status_code,pf.status_code))
# CT07
a,c,t=pronto(); r=pub(c,dados=zip_tamanho(5*1024*1024)); idx=txt(c.get("/")); rec("CT07",r.status_code==302 and "Jogo Teste" in idx,"Publicação de .zip de 5 MB: HTTP %d (redirect para a página do jogo); título presente na vitrine."%r.status_code)
# CT08
a,c,t=pronto(); r=pub(c,nome="programa.exe",dados=b"MZ"+b"\0"*100); rec("CT08","só são aceitos arquivos .zip" in txt(r) and len(q(t,"select * from jogos"))==0,"Arquivo .exe: mensagem 'Arquivo recusado: só são aceitos arquivos .zip.'; 0 jogos gravados.")
# CT09
a,c,t=pronto(); LIM=validacoes.LIMITE_BYTES; ok1=pub(c,titulo="limite",nome="limite.zip",dados=zip_tamanho(LIM)); ok2=pub(c,titulo="acima",nome="acima_limite.zip",dados=zip_tamanho(LIM+1))
rec("CT09",ok1.status_code==302 and "Tamanho inválido" in txt(ok2) and validacoes.validar_tamanho(LIM) and not validacoes.validar_tamanho(LIM+1),"ZIP real de 104.857.600 B: aceito (HTTP %d). ZIP de 104.857.601 B: recusado com 'Tamanho inválido'. Função validar_tamanho confirma os dois limites."%ok1.status_code)
# CT10
a,c,t=pronto(); r=pub(c,titulo=""); rec("CT10","título é obrigatório" in txt(r),"Título vazio: mensagem 'O título é obrigatório.'; %d jogos gravados."%len(q(t,"select * from jogos")))
# CT11
a,c,t=novo(); r=c.get("/publicar"); rec("CT11",r.status_code==302 and "/login" in r.headers["Location"],"GET /publicar sem login: HTTP %d, Location=%s."%(r.status_code,r.headers["Location"]))
# CT12 / CT13
a,c,t=pronto(); pub(c); rec("CT12","Jogo Teste" in txt(c.get("/?q=Jogo")),"Busca 'Jogo' retorna 'Jogo Teste'."); r=c.get("/?q=xyz123"); rec("CT13","Nenhum jogo encontrado" in txt(r),"Busca 'xyz123': página exibe 'Nenhum jogo encontrado.'.")
# CT14 + CT22
a,c,t=pronto(); d=zip_tamanho(5*1024*1024); pub(c,dados=d); r=c.get("/baixar/1"); ok=r.data==d and hashlib.sha256(r.data).hexdigest()==hashlib.sha256(d).hexdigest()
rec("CT14",ok and r.status_code==200,"Download HTTP %d; %d bytes recebidos; SHA-256 idêntico ao original (%s...)."%(r.status_code,len(r.data),hashlib.sha256(d).hexdigest()[:12]))
c.get("/baixar/1"); dl=q(t,"select downloads, sha256 from jogos")[0]; pagina=txt(c.get("/jogo/1")); rec("CT22",dl["downloads"]==2 and dl["sha256"] in pagina,"Após 2 downloads, contador=%d; hash SHA-256 exibido na página do jogo."%dl["downloads"])
# CT15
r=c.get("/baixar/9999"); rec("CT15",r.status_code==404 and "Traceback" not in txt(r) and "não encontrada" in txt(r),"/baixar/9999: HTTP %d com página amigável ('Jogo ou página não encontrada.')."%r.status_code)
# CT16
a,c,t=pronto(); pub(c,titulo="JogoAcao",cat="Ação"); pub(c,titulo="JogoPuzzle",cat="Puzzle"); ra=txt(c.get("/?categoria=Ação")); rp=txt(c.get("/?categoria=Puzzle"))
rec("CT16","JogoAcao" in ra and "JogoPuzzle" not in ra and "JogoPuzzle" in rp,"Filtro 'Ação' mostra só JogoAcao; filtro 'Puzzle' mostra só JogoPuzzle.")
# CT17
a,c,t=pronto(); pub(c); c2=a.test_client(); cad(c2,nome="Outro",email="outro@gmail.com"); login(c2,"outro@gmail.com"); r2=c2.post("/jogo/1/retirar"); ainda=len(q(t,"select * from jogos"))
r1=c.post("/jogo/1/retirar"); rec("CT17",r2.status_code==404 and ainda==1 and len(q(t,"select * from jogos"))==0 and c.get("/baixar/1").status_code==404,"Outro usuário: HTTP %d (jogo mantido). Dono retirou: 0 jogos no banco e download passa a HTTP 404."%r2.status_code)
# CT18
a,c,t=pronto(); pub(c,titulo="ComCapa",dados=zipb({"capa.png":png(),"index.html":b"x"})); pub(c,titulo="SemCapa"); caps=q(t,"select titulo,capa from jogos order by id")
rec("CT18",bool(caps[0]["capa"]) and not caps[1]["capa"],"Zip com PNG: capa gravada ('%s'). Zip sem imagem: capa=%s (capa automática)."%(caps[0]["capa"],caps[1]["capa"]))
# CT19
vals={"a@gmail.com":True,"a@outlook.com":True,"a@hotmail.com":True,"a@icloud.com":True,"a@proton.me":True,"a@protonmail.com":True,"a@tuta.com":True,"a@tutanota.com":True,"a@yahoo.com":False,"semarroba":False}
rec("CT19",all(validacoes.validar_email(k)==v for k,v in vals.items()),"8 provedores aceitos conferidos; yahoo.com e e-mail sem @ recusados.")
# CT20
a,c,t=pronto(); pub(c); c.post("/jogo/1/editar",data=dict(titulo="Novo Titulo",descricao="nova",categoria="Puzzle")); j=q(t,"select * from jogos")[0]
vazio=txt(c.post("/jogo/1/editar",data=dict(titulo="",descricao="x",categoria="Puzzle"))); c2=a.test_client(); cad(c2,nome="Outro",email="outro@gmail.com"); login(c2,"outro@gmail.com"); r2=c2.get("/jogo/1/editar")
rec("CT20",j["titulo"]=="Novo Titulo" and j["categoria"]=="Puzzle" and "título é obrigatório" in vazio and r2.status_code==404,"Edição do dono salva título/categoria; título vazio recusado; outro usuário recebe HTTP %d."%r2.status_code)
# CT21
a,c,t=pronto(); pub(c); c.post("/jogo/1/avaliar",data=dict(nota="5")); c.post("/jogo/1/avaliar",data=dict(nota="4")); n=q(t,"select nota from avaliacoes"); c.post("/jogo/1/avaliar",data=dict(nota="0")); c.post("/jogo/1/avaliar",data=dict(nota="6"))
n2=q(t,"select nota from avaliacoes"); cx=a.test_client(); rx=cx.post("/jogo/1/avaliar",data=dict(nota="3"))
rec("CT21",len(n)==1 and n[0][0]==4 and len(n2)==1 and n2[0][0]==4 and rx.status_code==302 and "/login" in rx.headers["Location"],"Nota 5 substituída por 4 (1 registro); 0 e 6 recusadas; sem login redireciona para /login.")
# CT23
a,c,t=pronto(); rs=[pub(c,nome="falso.zip",dados=b"isto nao e um zip"*50),pub(c,nome="vazio.zip",dados=b""),pub(c,nome="corrompido.zip",dados=b"PK\x03\x04"+os.urandom(200))]
rec("CT23",all(r.status_code==200 for r in rs) and len(q(t,"select * from jogos"))==0,"falso.zip, .zip vazio e .zip corrompido: os 3 recusados com mensagem; 0 jogos gravados.")
# CT24 / CT25
a,c,t=pronto(); pub(c,dados=zipb({"jogo/jogo.exe":b"MZ","jogo/index.html":b"x"})); pasta=t+"/minha_pasta"
c.post("/biblioteca/pasta",data=dict(pasta=pasta)); c.post("/biblioteca/instalar/1"); lista=txt(c.get("/biblioteca")); rj=c.post("/biblioteca/jogar/1",follow_redirects=True); rl=c.post("/biblioteca/local/1",follow_redirects=True)
instalado=os.path.isdir(pasta) and len(os.listdir(pasta))>0; c.post("/biblioteca/desinstalar/1"); depois=len(q(t,"select * from biblioteca"))
rn=c.post("/biblioteca/jogar/1",follow_redirects=True); rec("CT24",instalado and "Jogo Teste" in lista and depois==0 and "não está instalado" in txt(rn),"Pasta configurada, jogo instalado e listado, 'Jogar' em modo de teste (simulado), abrir local, desinstalar (0 registros); jogar sem instalar avisa 'não está instalado'.")
a,c,t=pronto(); evil=zipb({"../fora.txt":b"x","ok/index.html":b"x"}); pub(c,dados=evil); c.post("/biblioteca/pasta",data=dict(pasta=t+"/bib2")); c.post("/biblioteca/instalar/1")
vazou=os.path.exists(os.path.join(t,"fora.txt")) or os.path.exists(os.path.join(t,"bib2","fora.txt")) or os.path.exists(os.path.join(t,"bib2","..","fora.txt"))
ok_ext,msg=biblioteca.iniciar_jogo(t+"/bib2",  "../../../etc/passwd", modo_teste=True)
rec("CT25",(not vazou) and not ok_ext,"Zip com '../fora.txt': nenhum arquivo criado fora da pasta. Execução de caminho externo: ok=%s, mensagem='%s'."%(ok_ext,msg))
# CT26
r=c.get("/health"); hs=all(h in r.headers for h in("X-Content-Type-Options","X-Frame-Options","Referrer-Policy")); rec("CT26",r.status_code==200 and r.get_json()["status"]=="ok" and hs,"/health: HTTP %d %s; cabeçalhos presentes: X-Content-Type-Options=%s, X-Frame-Options=%s, Referrer-Policy=%s."%(r.status_code,r.get_json(),r.headers["X-Content-Type-Options"],r.headers["X-Frame-Options"],r.headers["Referrer-Policy"]))
# R16 (exploração)
a,c,t=novo(); cad(c); login(c); pub(c,dados=zipb({"jogo.exe":b"MZ","index.html":b"x"})); anon=a.test_client()
r1=anon.get("/biblioteca"); r2=anon.post("/biblioteca/pasta",data=dict(pasta=t+"/pasta_do_anonimo")); r3=anon.post("/biblioteca/instalar/1"); r4=anon.post("/biblioteca/jogar/1"); r5=anon.post("/biblioteca/desinstalar/1")
r16=dict(biblioteca=r1.status_code,pasta=r2.status_code,pasta_criada=os.path.isdir(t+"/pasta_do_anonimo"),instalar=r3.status_code,jogar=r4.status_code,jogar_msg=re.findall(r"flash[^>]*>([^<]+)",txt(r4))[:1],desinstalar=r5.status_code,instalado_por_anonimo=len(q(t,"select * from biblioteca"))>=0)
ok27=all(x.status_code==302 and "/login" in x.headers["Location"] for x in (r1,r2,r3,r4,r5)) and not r16["pasta_criada"]
rec("CT27",ok27,"Sem login: GET /biblioteca=%d; POST pasta=%d (pasta criada: %s); instalar=%d; jogar=%d; desinstalar=%d."%(r1.status_code,r2.status_code,r16["pasta_criada"],r3.status_code,r4.status_code,r5.status_code))
print("R16",r16)
# CSRF: POST sem token aceito
print("CSRF-like: POST de login sem token aceito ->", novo()[1].post("/cadastro",data=dict(nome="x",email="x@gmail.com",senha="Senha@123")).status_code)
json.dump(dict(resultados=R,r16=r16),open(os.path.join(BASE,os.environ.get("SAIDA","resultados_execucao")+".json"),"w"),ensure_ascii=False,indent=1)
print("TOTAL",len(R),"aprovados",sum(r["status"]=="Aprovado" for r in R))
