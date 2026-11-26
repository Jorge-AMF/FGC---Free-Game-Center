<p align="center">
  <img src="banner.png" alt="FGC – Free Game Center" width="100%">
</p>

<h1 align="center">FGC – Free Game Center</h1>

<p align="center">
  <b>Catálogo web local de jogos gratuitos</b>, com vitrine estilo loja, publicação de jogos em <code>.zip</code>, containerização Docker e suíte completa de testes automatizados de QA.<br>
  Projeto acadêmico de <b>Garantia da Qualidade de Software</b> – IBMR (Barra).
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-3-000000?logo=flask&logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-WAL-003B57?logo=sqlite&logoColor=white">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white">
  <img alt="Testes" src="https://img.shields.io/badge/testes%20QA-158%20passando-brightgreen">
  <img alt="Cobertura Validações" src="https://img.shields.io/badge/cobertura%20(valida%C3%A7%C3%B5es)-100%25-brightgreen">
  <img alt="Cobertura Global" src="https://img.shields.io/badge/cobertura%20global%20de%20ramos-92%25-brightgreen">
  <img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white">
  <img alt="Licença" src="https://img.shields.io/badge/licen%C3%A7a-MIT-blue">
</p>

---

## Sobre o projeto

O **FGC (Free Game Center)** é um site feito para rodar no próprio computador (inclusive direto de um **pendrive e sem internet**) ou em **containers Docker**, onde qualquer pessoa pode **publicar** e **baixar** jogos gratuitos.

### A ideia

As grandes lojas de jogos são voltadas, em geral, a jogos pagos, e quem cria jogos pequenos e gratuitos (estudantes, jogos de *game jam*, projetos independentes) nem sempre tem um lugar simples para divulgá-los. Quem procura jogo grátis, por outro lado, acaba garimpando em vários sites.

A ideia foi criar uma **"vitrine" simples, só de jogos gratuitos**: o desenvolvedor se cadastra, envia o jogo em `.zip` e ele aparece em destaque para qualquer visitante baixar. O visual é escuro, com detalhes dourados e um ícone de espada em pixel art.

### Para que ele foi feito

Na disciplina de **Garantia da Qualidade de um Produto de Software**, o desafio era **planejar, executar e gerenciar testes** de um produto. Em vez de só testar um sistema pronto, a equipe **idealizou e desenvolveu o produto** e o usou como base para um ciclo completo de qualidade: requisitos, análise de riscos, estratégia de testes, matriz de rastreabilidade, testes automatizados de unidade e integração, medição de cobertura de ramos e decisão de liberação.

## Funcionalidades

- **Cadastro e login** com validações: e-mail de provedores aceitos, senha forte guardada com *hash* e sessão de usuário.
- **Publicar jogo** em `.zip` (até 100 MB) com validação real de integridade binária do pacote ZIP, título, descrição e categoria.
- **Vitrine** com **roda de destaques** (gira ao clicar nos jogos laterais ou nas setas) e grade de jogos com média de estrelas.
- **Abas de categorias** (Ação, Aventura, Estratégia, Simulação, Puzzle, Outros) e **busca** por título.
- **Capas automáticas**: usa uma imagem de dentro do `.zip` (inspecionada por *magic bytes* com segurança) ou gera uma capa SVG exclusiva para cada título.
- **Página do jogo** com "criado por", **contador de downloads**, **hash de integridade SHA-256**, **sistema de avaliação por estrelas (1 a 5)**, botão **Instalar na Biblioteca / ▶ Jogar** e botão de **download do `.zip`**.
- **Biblioteca Local (estilo Launcher Steam/Itch.io)**: permite escolher a pasta onde os jogos serão instalados, descompacta o `.zip` automaticamente com proteção contra *Zip Slip (Path Traversal)*, localiza o arquivo executável principal (`.exe`, `.bat` ou `index.html`, ignorando desinstaladores) e transforma o botão em **▶ Jogar** para abrir o jogo com 1 clique.
- **Meu perfil (CRUD completo)**: dados do cadastro, jogos publicados, contador de downloads e botões **Editar** (atualiza título, descrição e categoria sem reenviar o `.zip`) e **Retirar** (só o dono edita ou retira).
- **Observabilidade e Segurança Web**: endpoint `/health` (healthcheck JSON) e cabeçalhos de proteção OWASP (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin`).
- **Funciona offline em pendrive** (Python portátil + launcher `FGC.exe` que abre o site em janela própria, sem janela de CMD) **ou via Docker**.
- **Modo demonstração**: mostra, em uma janela de texto, por onde o código passa enquanto o site é usado.

## Como rodar

### Opção 1: Windows / Pendrive (recomendado para uso offline)

1. Baixe o `FGC-v1.0-windows.zip` na aba **[Releases](../../releases)** (ou use a pasta `FGC/`).
2. Dê dois cliques em **`FGC.exe`** (ou em **`FGC/ABRIR_FGC.bat`**).
   Na primeira vez ele prepara o Python portátil (precisa de internet só nessa vez). Depois funciona 100% sem internet.

### Opção 2: Com Docker e Docker Compose

Ideal para rodar em ambiente padronizado (Windows, Linux ou macOS) ou executar a suíte de testes isoladamente:

```bash
# Subir o servidor web do FGC em background (acessível em http://localhost:5000)
docker compose up --build -d

# Rodar a bateria completa de 127 testes QA e gerar o relatório de cobertura via Docker
docker compose --profile qa run --rm fgc-qa-tests
```

### Opção 3: Pelo código-fonte (Python local)

```bash
git clone https://github.com/Jorge-AMF/FGC---Free-Game-Center.git
cd FGC---Free-Game-Center
pip install -r FGC/requirements.txt
python FGC/app.py    # abre http://127.0.0.1:5000
```

### Jogos de exemplo

Os jogos de exemplo **não** estão neste repositório (cada um tem a sua própria licença). Para ter a vitrine preenchida, coloque os `.zip` na pasta `FGC/jogos_exemplo/`, sem extrair e sem renomear. O FGC os carrega ao iniciar. Veja `FGC/jogos_exemplo/LEIA-ME.txt` para dar uma capa a cada jogo.

## Testes e Qualidade de Software (QA)

O projeto conta com um **plano de testes documentado** (estratégia por nível, matriz de rastreabilidade requisito × caso de teste, critérios de entrada, saída e aprovação) e uma suíte expandida de **158 testes automatizados com Pytest**, atingindo **100% de cobertura de ramos nas regras de negócio (`validacoes.py`)** e **92% de cobertura global de ramos em toda a aplicação**.

| Nível | O que cobre | Técnica de QA |
|---|---|---|
| **Unidade (`validacoes.py`)** | E-mail (8 provedores), senha forte, extensão `.zip`, tamanho (100 MB), título e categorias | Caixa-branca, Análise de Valor-Limite (BVA), Classes de Equivalência, Testes Parametrizados |
| **Unidade (`capas.py`, `rastro.py`, `exemplos.py`)** | Assinatura binária (*magic bytes* PNG/JPG/WEBP), limite de 4 MB, extração segura de `.zip`, logger de demonstração e carga idempotente de exemplos | Caixa-branca, Testes de Robustez e Isolamento com `tmp_path` e `monkeypatch` |
| **Integração (`app.py`)** | Rotas HTTP, banco SQLite (WAL), autenticação, proteção de rotas, erros `404`/`413` e upload/download | Cliente de testes do Flask |
| **Sistema (E2E)** | Fluxo completo do usuário: cadastrar, entrar, publicar, buscar, filtrar, baixar e retirar | Caixa-preta / End-to-End |

### Como rodar os testes automatizados

Você pode executar toda a suíte de testes e gerar o relatório visual de cobertura (`FGC/htmlcov/index.html`) de três formas:

```bash
# 1. Script automatizado multiplataforma (Python)
python executar_testes_qa.py --abrir-html

# 2. Script Batch no Windows (dois cliques ou via terminal)
rodar_testes.bat

# 3. Diretamente via Pytest
pytest -v --cov=app --cov=validacoes --cov=capas --cov=exemplos --cov=rastro --cov-branch --cov-report=term-missing
```

## Regras de negócio

| ID | Regra |
|---|---|
| RN01 | O e-mail é único por conta. |
| RN02 | Senha com no mínimo 8 caracteres, com maiúscula, minúscula, número e caractere especial. |
| RN03 | O upload aceita somente arquivos `.zip`. |
| RN04 | Tamanho máximo do arquivo: 100 MB (`104.857.600` bytes). |
| RN05 | O título do jogo é obrigatório. |
| RN06 | Só usuários autenticados publicam; listar e baixar é livre. |
| RN07 | Todos os jogos são gratuitos. |
| RN08 | O e-mail precisa ser de um provedor aceito (Gmail, Outlook, Hotmail, iCloud, Proton, Tuta). |
| RN09 | A avaliação por estrelas deve ser um número inteiro de 1 a 5 (1 voto por usuário por jogo, atualizável). |

## Estrutura do projeto

```text
.
├── FGC/
│   ├── app.py                  # servidor Flask: rotas, banco SQLite (WAL + índices) e regras do site
│   ├── validacoes.py           # regras de negócio (e-mail, senha, arquivo, título, categoria)
│   ├── capas.py                # extração segura de capa a partir de imagem dentro do .zip
│   ├── exemplos.py             # carga otimizada dos jogos de exemplo
│   ├── rastro.py               # modo demonstração (FGC_DEMO=1)
│   ├── templates/              # páginas HTML (Jinja2) e gerador de capas SVG
│   ├── static/                 # CSS, fonte Pixelify Sans e ícones
│   ├── tests/                  # suíte de testes (sistema, unidade e integração)
│   ├── tools/                  # scripts auxiliares e código-fonte do launcher em C (Windows)
│   ├── docs/                   # plano de testes, pré-projeto e imagens
│   ├── ABRIR_FGC.bat           # inicializador (prepara o Python portátil na 1ª vez)
│   ├── DEMO_FGC.bat            # modo demonstração
│   └── rodar_testes.bat        # executor de testes + relatório HTML de cobertura
├── tests/                      # suíte de testes unitários padrões de QA (espelhada na raiz)
├── ejecutar_testes_qa.py       # script Python automatizado para rodar testes e cobertura
├── rodar_testes.bat            # atalho na raiz para rodar a suíte completa de testes QA
├── Dockerfile                  # imagem Docker da aplicação e ambiente de testes
├── docker-compose.yml          # orquestração dos serviços fgc-web e fgc-qa-tests
└── pytest.ini                  # configuração global do Pytest
```

## Decisões técnicas e de performance

- **Flask + SQLite em modo WAL**: leves, sem servidor externo para instalar, com `PRAGMA journal_mode=WAL` e índices compostos (`idx_jogos_categoria_id`, `idx_jogos_usuario_id`) para consultas rápidas mesmo rodando direto de pendrives USB.
- **Regras de validação isoladas** (`validacoes.py`): funções puras e fáceis de testar unitariamente com 100% de cobertura de ramos.
- **Segurança**: senhas com hash (`Werkzeug`), SQL 100% parametrizado (contra SQL Injection), *autoescape* do Jinja2 (contra XSS), inspeção dos 12 bytes iniciais (*magic bytes*) antes de descomprimir imagens do `.zip` (limite de 4 MB, sem executar nada) e verificação estrita de autoria ao retirar jogos.
- **Front-end otimizado**: imagens com `loading="lazy" decoding="async"`, cache de estáticos configurado e capas automáticas em SVG determinístico sem colisão de IDs no DOM.
- **Launcher nativo em C** (`FGC/tools/launcher`): inicia o servidor em segundo plano, abre o site em janela dedicada (modo `--app`) e encerra a árvore de processos ao fechar.

## Limitações conhecidas

- O e-mail só é validado por formato e provedor: **não há confirmação** de que a caixa existe (isso exigiria envio de e-mail e internet).
- O upload é validado por extensão e tamanho: **não há verificação de vírus** nem moderação de conteúdo.
- Usa o servidor embutido do Flask, pensado para **uso local/acadêmico**, não para exposição direta na internet pública sem um servidor WSGI/proxy reverso.

## Documentação

- 📄 [Estratégia e Plano de Testes](Estrategia_e_Plano_de_Testes_FGC.pdf)
- 📄 [Adendo à Estratégia e Plano de Testes](Adendo_Estrategia_e_Plano_de_Testes_FGC.pdf)
- 📄 [Guia de Testes do FGC](Guia%20de%20Testes%20do%20FGC.pdf)
- 📄 [Mapa do Projeto FGC – arquivo por arquivo](Mapa%20do%20Projeto%20FGC%20%E2%80%93%20arquivo%20por%20arquivo.pdf)
- 📝 [Registro de Mudanças de Escopo](Registro_de_Mudan%C3%A7as_de_Escopo_FGC.pdf)

## Autoria e créditos

- **Ideia e desenvolvimento:** Jorge Andrade Marcelino Fernandes.
- **Equipe da disciplina (planejamento e testes):** Davi, Layo e Renan.
- **Desenvolvimento com apoio de IA:** parte do código, dos testes e da documentação contou com apoio de assistentes de IA; as decisões de produto, a revisão e a validação foram feitas pela equipe.
- **Fonte** [Pixelify Sans](https://fonts.google.com/specimen/Pixelify+Sans) (licença OFL), incluída em `FGC/static/fonts/`.
- **Jogos de exemplo** (não incluídos aqui), projetos de terceiros com licenças próprias:
  [Teeworlds](https://teeworlds.com), [OpenTTD](https://www.openttd.org), [Luanti](https://www.luanti.org), [Mindustry](https://anuke.itch.io/mindustry) e a [Coleção de Puzzles de Simon Tatham](https://www.chiark.greenend.org.uk/~sgtatham/puzzles/).

## Licença

Código sob a licença **MIT**: veja [LICENSE](LICENSE).

---

## English summary

**FGC – Free Game Center** is a local, offline-capable web catalog of free games built with **Python, Flask and SQLite (WAL mode)**. Users sign up, upload games as `.zip` files (up to 100 MB) and visitors can browse a storefront-style showcase, filter by category, search and download. It runs both from a USB stick on Windows (via a native launcher) and via **Docker Compose**, shipping with **127 automated QA tests (pytest)** and a documented test plan with requirement-to-test traceability (100% branch coverage on validation rules, 94% overall branch coverage).
