<p align="center">
  <img src="docs/img/banner.png" alt="FGC â€“ Free Game Center" width="100%">
</p>

<h1 align="center">FGC â€“ Free Game Center</h1>

<p align="center">
  <b>CatÃ¡logo web local de jogos gratuitos</b>, com vitrine estilo loja, publicaÃ§Ã£o de jogos em <code>.zip</code>, containerizaÃ§Ã£o Docker e suÃ­te completa de testes automatizados de QA.<br>
  Projeto acadÃªmico de <b>Garantia da Qualidade de Software</b> â€“ IBMR (Barra).
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-3-000000?logo=flask&logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-WAL-003B57?logo=sqlite&logoColor=white">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white">
  <img alt="Testes" src="https://img.shields.io/badge/testes%20QA-158%20passando-brightgreen">
  <img alt="Cobertura ValidaÃ§Ãµes" src="https://img.shields.io/badge/cobertura%20(valida%C3%A7%C3%B5es)-100%25-brightgreen">
  <img alt="Cobertura Global" src="https://img.shields.io/badge/cobertura%20global%20de%20ramos-92%25-brightgreen">
  <img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white">
  <img alt="LicenÃ§a" src="https://img.shields.io/badge/licen%C3%A7a-MIT-blue">
</p>

---

## Sobre o projeto

O **FGC (Free Game Center)** Ã© um site feito para rodar no prÃ³prio computador (inclusive direto de um **pendrive e sem internet**) ou em **containers Docker**, onde qualquer pessoa pode **publicar** e **baixar** jogos gratuitos.

### A ideia

As grandes lojas de jogos sÃ£o voltadas, em geral, a jogos pagos, e quem cria jogos pequenos e gratuitos (estudantes, jogos de *game jam*, projetos independentes) nem sempre tem um lugar simples para divulgÃ¡-los. Quem procura jogo grÃ¡tis, por outro lado, acaba garimpando em vÃ¡rios sites.

A ideia foi criar uma **"vitrine" simples, sÃ³ de jogos gratuitos**: o desenvolvedor se cadastra, envia o jogo em `.zip` e ele aparece em destaque para qualquer visitante baixar. O visual Ã© escuro, com detalhes dourados e um Ã­cone de espada em pixel art.

### Para que ele foi feito

Na disciplina de **Garantia da Qualidade de um Produto de Software**, o desafio era **planejar, executar e gerenciar testes** de um produto. Em vez de sÃ³ testar um sistema pronto, a equipe **idealizou e desenvolveu o produto** e o usou como base para um ciclo completo de qualidade: requisitos, anÃ¡lise de riscos, estratÃ©gia de testes, matriz de rastreabilidade, testes automatizados de unidade e integraÃ§Ã£o, mediÃ§Ã£o de cobertura de ramos e decisÃ£o de liberaÃ§Ã£o.

## Funcionalidades

- **Cadastro e login** com validaÃ§Ãµes: e-mail de provedores aceitos, senha forte guardada com *hash* e sessÃ£o de usuÃ¡rio.
- **Publicar jogo** em `.zip` (atÃ© 100 MB) com validaÃ§Ã£o real de integridade binÃ¡ria do pacote ZIP, tÃ­tulo, descriÃ§Ã£o e categoria.
- **Vitrine** com **roda de destaques** (gira ao clicar nos jogos laterais ou nas setas) e grade de jogos com mÃ©dia de estrelas.
- **Abas de categorias** (AÃ§Ã£o, Aventura, EstratÃ©gia, SimulaÃ§Ã£o, Puzzle, Outros) e **busca** por tÃ­tulo.
- **Capas automÃ¡ticas**: usa uma imagem de dentro do `.zip` (inspecionada por *magic bytes* com seguranÃ§a) ou gera uma capa SVG exclusiva para cada tÃ­tulo.
- **PÃ¡gina do jogo** com "criado por", **contador de downloads**, **hash de integridade SHA-256**, **sistema de avaliaÃ§Ã£o por estrelas (1 a 5)**, botÃ£o **Instalar na Biblioteca / â–¶ Jogar** e botÃ£o de **download do `.zip`**.
- **Biblioteca Local (estilo Launcher Steam/Itch.io)**: permite escolher a pasta onde os jogos serÃ£o instalados, descompacta o `.zip` automaticamente com proteÃ§Ã£o contra *Zip Slip (Path Traversal)*, localiza o arquivo executÃ¡vel principal (`.exe`, `.bat` ou `index.html`, ignorando desinstaladores) e transforma o botÃ£o em **â–¶ Jogar** para abrir o jogo com 1 clique.
- **Meu perfil (CRUD completo)**: dados do cadastro, jogos publicados, contador de downloads e botÃµes **Editar** (atualiza tÃ­tulo, descriÃ§Ã£o e categoria sem reenviar o `.zip`) e **Retirar** (sÃ³ o dono edita ou retira).
- **Observabilidade e SeguranÃ§a Web**: endpoint `/health` (healthcheck JSON) e cabeÃ§alhos de proteÃ§Ã£o OWASP (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin`).
- **Funciona offline em pendrive** (Python portÃ¡til + launcher `FGC.exe` que abre o site em janela prÃ³pria, sem janela de CMD) **ou via Docker**.
- **Modo demonstraÃ§Ã£o**: mostra, em uma janela de texto, por onde o cÃ³digo passa enquanto o site Ã© usado.

## Como rodar

### OpÃ§Ã£o 1: Windows / Pendrive (recomendado para uso offline)

1. Baixe o `FGC-v1.0-windows.zip` na aba **[Releases](../../releases)** (ou use a pasta `FGC/`).
2. DÃª dois cliques em **`FGC.exe`** (ou em **`FGC/ABRIR_FGC.bat`**).
   Na primeira vez ele prepara o Python portÃ¡til (precisa de internet sÃ³ nessa vez). Depois funciona 100% sem internet.

### OpÃ§Ã£o 2: Com Docker e Docker Compose

Ideal para rodar em ambiente padronizado (Windows, Linux ou macOS) ou executar a suÃ­te de testes isoladamente:

```bash
# Subir o servidor web do FGC em background (acessÃ­vel em http://localhost:5000)
docker compose up --build -d

# Rodar a bateria completa de 127 testes QA e gerar o relatÃ³rio de cobertura via Docker
docker compose --profile qa run --rm fgc-qa-tests
```

### OpÃ§Ã£o 3: Pelo cÃ³digo-fonte (Python local)

```bash
git clone https://github.com/Jorge-AMF/FGC---Free-Game-Center.git
cd FGC---Free-Game-Center
pip install -r FGC/requirements.txt
python FGC/app.py    # abre http://127.0.0.1:5000
```

### Jogos de exemplo

Os jogos de exemplo **nÃ£o** estÃ£o neste repositÃ³rio (cada um tem a sua prÃ³pria licenÃ§a). Para ter a vitrine preenchida, coloque os `.zip` na pasta `FGC/jogos_exemplo/`, sem extrair e sem renomear. O FGC os carrega ao iniciar. Veja `FGC/jogos_exemplo/LEIA-ME.txt` para dar uma capa a cada jogo.

## Testes e Qualidade de Software (QA)

O projeto conta com um **plano de testes documentado** (estratÃ©gia por nÃ­vel, matriz de rastreabilidade requisito Ã— caso de teste, critÃ©rios de entrada, saÃ­da e aprovaÃ§Ã£o) e uma suÃ­te expandida de **158 testes automatizados com Pytest**, atingindo **100% de cobertura de ramos nas regras de negÃ³cio (`validacoes.py`)** e **92% de cobertura global de ramos em toda a aplicaÃ§Ã£o**.

| NÃ­vel | O que cobre | TÃ©cnica de QA |
|---|---|---|
| **Unidade (`validacoes.py`)** | E-mail (8 provedores), senha forte, extensÃ£o `.zip`, tamanho (100 MB), tÃ­tulo e categorias | Caixa-branca, AnÃ¡lise de Valor-Limite (BVA), Classes de EquivalÃªncia, Testes Parametrizados |
| **Unidade (`capas.py`, `rastro.py`, `exemplos.py`)** | Assinatura binÃ¡ria (*magic bytes* PNG/JPG/WEBP), limite de 4 MB, extraÃ§Ã£o segura de `.zip`, logger de demonstraÃ§Ã£o e carga idempotente de exemplos | Caixa-branca, Testes de Robustez e Isolamento com `tmp_path` e `monkeypatch` |
| **IntegraÃ§Ã£o (`app.py`)** | Rotas HTTP, banco SQLite (WAL), autenticaÃ§Ã£o, proteÃ§Ã£o de rotas, erros `404`/`413` e upload/download | Cliente de testes do Flask |
| **Sistema (E2E)** | Fluxo completo do usuÃ¡rio: cadastrar, entrar, publicar, buscar, filtrar, baixar e retirar | Caixa-preta / End-to-End |

### Como rodar os testes automatizados

VocÃª pode executar toda a suÃ­te de testes e gerar o relatÃ³rio visual de cobertura (`FGC/htmlcov/index.html`) de trÃªs formas:

```bash
# 1. Script automatizado multiplataforma (Python)
python executar_testes_qa.py --abrir-html

# 2. Script Batch no Windows (dois cliques ou via terminal)
rodar_testes.bat

# 3. Diretamente via Pytest
pytest -v --cov=app --cov=validacoes --cov=capas --cov=exemplos --cov=rastro --cov-branch --cov-report=term-missing
```

## Regras de negÃ³cio

| ID | Regra |
|---|---|
| RN01 | O e-mail Ã© Ãºnico por conta. |
| RN02 | Senha com no mÃ­nimo 8 caracteres, com maiÃºscula, minÃºscula, nÃºmero e caractere especial. |
| RN03 | O upload aceita somente arquivos `.zip`. |
| RN04 | Tamanho mÃ¡ximo do arquivo: 100 MB (`104.857.600` bytes). |
| RN05 | O tÃ­tulo do jogo Ã© obrigatÃ³rio. |
| RN06 | SÃ³ usuÃ¡rios autenticados publicam; listar e baixar Ã© livre. |
| RN07 | Todos os jogos sÃ£o gratuitos. |
| RN08 | O e-mail precisa ser de um provedor aceito (Gmail, Outlook, Hotmail, iCloud, Proton, Tuta). |
| RN09 | A avaliaÃ§Ã£o por estrelas deve ser um nÃºmero inteiro de 1 a 5 (1 voto por usuÃ¡rio por jogo, atualizÃ¡vel). |

## Estrutura do projeto

```text
.
â”œâ”€â”€ FGC/
â”‚   â”œâ”€â”€ app.py                  # servidor Flask: rotas, banco SQLite (WAL + Ã­ndices) e regras do site
â”‚   â”œâ”€â”€ validacoes.py           # regras de negÃ³cio (e-mail, senha, arquivo, tÃ­tulo, categoria)
â”‚   â”œâ”€â”€ capas.py                # extraÃ§Ã£o segura de capa a partir de imagem dentro do .zip
â”‚   â”œâ”€â”€ exemplos.py             # carga otimizada dos jogos de exemplo
â”‚   â”œâ”€â”€ rastro.py               # modo demonstraÃ§Ã£o (FGC_DEMO=1)
â”‚   â”œâ”€â”€ templates/              # pÃ¡ginas HTML (Jinja2) e gerador de capas SVG
â”‚   â”œâ”€â”€ static/                 # CSS, fonte Pixelify Sans e Ã­cones
â”‚   â”œâ”€â”€ tests/                  # suÃ­te de testes (sistema, unidade e integraÃ§Ã£o)
â”‚   â”œâ”€â”€ tools/                  # scripts auxiliares e cÃ³digo-fonte do launcher em C (Windows)
â”‚   â”œâ”€â”€ docs/                   # plano de testes, prÃ©-projeto e imagens
â”‚   â”œâ”€â”€ ABRIR_FGC.bat           # inicializador (prepara o Python portÃ¡til na 1Âª vez)
â”‚   â”œâ”€â”€ DEMO_FGC.bat            # modo demonstraÃ§Ã£o
â”‚   â””â”€â”€ rodar_testes.bat        # executor de testes + relatÃ³rio HTML de cobertura
â”œâ”€â”€ tests/                      # suÃ­te de testes unitÃ¡rios padrÃµes de QA (espelhada na raiz)
â”œâ”€â”€ ejecutar_testes_qa.py       # script Python automatizado para rodar testes e cobertura
â”œâ”€â”€ rodar_testes.bat            # atalho na raiz para rodar a suÃ­te completa de testes QA
â”œâ”€â”€ Dockerfile                  # imagem Docker da aplicaÃ§Ã£o e ambiente de testes
â”œâ”€â”€ docker-compose.yml          # orquestraÃ§Ã£o dos serviÃ§os fgc-web e fgc-qa-tests
â””â”€â”€ pytest.ini                  # configuraÃ§Ã£o global do Pytest
```

## DecisÃµes tÃ©cnicas e de performance

- **Flask + SQLite em modo WAL**: leves, sem servidor externo para instalar, com `PRAGMA journal_mode=WAL` e Ã­ndices compostos (`idx_jogos_categoria_id`, `idx_jogos_usuario_id`) para consultas rÃ¡pidas mesmo rodando direto de pendrives USB.
- **Regras de validaÃ§Ã£o isoladas** (`validacoes.py`): funÃ§Ãµes puras e fÃ¡ceis de testar unitariamente com 100% de cobertura de ramos.
- **SeguranÃ§a**: senhas com hash (`Werkzeug`), SQL 100% parametrizado (contra SQL Injection), *autoescape* do Jinja2 (contra XSS), inspeÃ§Ã£o dos 12 bytes iniciais (*magic bytes*) antes de descomprimir imagens do `.zip` (limite de 4 MB, sem executar nada) e verificaÃ§Ã£o estrita de autoria ao retirar jogos.
- **Front-end otimizado**: imagens com `loading="lazy" decoding="async"`, cache de estÃ¡ticos configurado e capas automÃ¡ticas em SVG determinÃ­stico sem colisÃ£o de IDs no DOM.
- **Launcher nativo em C** (`FGC/tools/launcher`): inicia o servidor em segundo plano, abre o site em janela dedicada (modo `--app`) e encerra a Ã¡rvore de processos ao fechar.

## LimitaÃ§Ãµes conhecidas

- O e-mail sÃ³ Ã© validado por formato e provedor: **nÃ£o hÃ¡ confirmaÃ§Ã£o** de que a caixa existe (isso exigiria envio de e-mail e internet).
- O upload Ã© validado por extensÃ£o e tamanho: **nÃ£o hÃ¡ verificaÃ§Ã£o de vÃ­rus** nem moderaÃ§Ã£o de conteÃºdo.
- Usa o servidor embutido do Flask, pensado para **uso local/acadÃªmico**, nÃ£o para exposiÃ§Ã£o direta na internet pÃºblica sem um servidor WSGI/proxy reverso.

## DocumentaÃ§Ã£o

- ðŸ“„ [EstratÃ©gia e Plano de Testes](Estrategia_e_Plano_de_Testes_FGC.pdf)
- ðŸ“„ [Adendo Ã  EstratÃ©gia e Plano de Testes](Adendo_Estrategia_e_Plano_de_Testes_FGC.pdf)
- ðŸ“„ [Guia de Testes do FGC](Guia%20de%20Testes%20do%20FGC.pdf)
- ðŸ“„ [Mapa do Projeto FGC â€“ arquivo por arquivo](Mapa%20do%20Projeto%20FGC%20%E2%80%93%20arquivo%20por%20arquivo.pdf)
- ðŸ“ [Registro de MudanÃ§as de Escopo](Registro_de_Mudan%C3%A7as_de_Escopo_FGC.pdf)

## Autoria e crÃ©ditos

- **Ideia e desenvolvimento:** Jorge Andrade Marcelino Fernandes.
- **Equipe da disciplina (planejamento e testes):** Davi, Layo e Renan.
- **Desenvolvimento com apoio de IA:** parte do cÃ³digo, dos testes e da documentaÃ§Ã£o contou com apoio de assistentes de IA; as decisÃµes de produto, a revisÃ£o e a validaÃ§Ã£o foram feitas pela equipe.
- **Fonte** [Pixelify Sans](https://fonts.google.com/specimen/Pixelify+Sans) (licenÃ§a OFL), incluÃ­da em `FGC/static/fonts/`.
- **Jogos de exemplo** (nÃ£o incluÃ­dos aqui), projetos de terceiros com licenÃ§as prÃ³prias:
  [Teeworlds](https://teeworlds.com), [OpenTTD](https://www.openttd.org), [Luanti](https://www.luanti.org), [Mindustry](https://anuke.itch.io/mindustry) e a [ColeÃ§Ã£o de Puzzles de Simon Tatham](https://www.chiark.greenend.org.uk/~sgtatham/puzzles/).

## LicenÃ§a

CÃ³digo sob a licenÃ§a **MIT**: veja [LICENSE](LICENSE).

---

## English summary

**FGC â€“ Free Game Center** is a local, offline-capable web catalog of free games built with **Python, Flask and SQLite (WAL mode)**. Users sign up, upload games as `.zip` files (up to 100 MB) and visitors can browse a storefront-style showcase, filter by category, search and download. It runs both from a USB stick on Windows (via a native launcher) and via **Docker Compose**, shipping with **127 automated QA tests (pytest)** and a documented test plan with requirement-to-test traceability (100% branch coverage on validation rules, 94% overall branch coverage).
