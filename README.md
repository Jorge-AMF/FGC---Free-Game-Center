<p align="center">
  <img src="docs/img/banner.png" alt="FGC – Free Game Center" width="100%">
</p>

<h1 align="center">FGC – Free Game Center</h1>

<p align="center">
  <b>Catálogo web local de jogos gratuitos</b>, com vitrine estilo loja, publicação de jogos em <code>.zip</code> e uma suíte de testes automatizados.<br>
  Projeto acadêmico de <b>Garantia da Qualidade de Software</b> – IBMR (Barra).
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-3-000000?logo=flask&logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white">
  <img alt="Testes" src="https://img.shields.io/badge/testes-20%20passando-brightgreen">
  <img alt="Cobertura" src="https://img.shields.io/badge/cobertura%20de%20ramos%20(valida%C3%A7%C3%B5es)-100%25-brightgreen">
  <img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white">
  <img alt="Licença" src="https://img.shields.io/badge/licen%C3%A7a-MIT-blue">
</p>

---

## Sobre o projeto

O **FGC (Free Game Center)** é um site, feito para rodar no próprio computador (inclusive de um pendrive e **sem internet**), onde qualquer pessoa pode **publicar** e **baixar** jogos gratuitos.

### A ideia

As grandes lojas de jogos são voltadas, em geral, a jogos pagos, e quem cria jogos pequenos e gratuitos (estudantes, jogos de *game jam*, projetos independentes) nem sempre tem um lugar simples para divulgá-los. Quem procura jogo grátis, por outro lado, acaba garimpando em vários sites.

A ideia foi criar uma **"vitrine" simples, só de jogos gratuitos**: o desenvolvedor se cadastra, envia o jogo em `.zip` e ele aparece em destaque para qualquer visitante baixar. O visual é escuro, com detalhes dourados e um ícone de espada em pixel art.

### Para que ele foi feito

Na disciplina de **Garantia da Qualidade de um Produto de Software**, o desafio era **planejar, executar e gerenciar testes** de um produto. Em vez de só testar um sistema pronto, eu **idealizei e desenvolvi o produto** e o usei como base para um ciclo completo de qualidade: requisitos, riscos, estratégia de testes, rastreabilidade, testes automatizados, medição de cobertura e decisão de liberação.

## Funcionalidades

- **Cadastro e login** com validações: e-mail de provedores aceitos, senha forte guardada com *hash* e sessão de usuário.
- **Publicar jogo** em `.zip` (até 100 MB) com título, descrição e categoria.
- **Vitrine** com **roda de destaques** (gira ao clicar nos jogos laterais ou nas setas) e grade de jogos.
- **Abas de categorias** (Ação, Aventura, Estratégia, Simulação, Puzzle, Outros) e **busca** por título.
- **Capas automáticas**: usa uma imagem de dentro do `.zip` (lida com segurança) ou gera uma capa única para cada título.
- **Página do jogo** com "criado por" e **download**.
- **Meu perfil**: dados do cadastro, jogos publicados e botão **Retirar** (só o dono retira).
- **Funciona offline** e pode ser levado em um **pendrive** (Python portátil + launcher `FGC.exe` que abre o site em janela própria, sem janela de CMD).
- **Modo demonstração**: mostra, em uma janela de texto, por onde o código passa enquanto o site é usado.

## Capturas de tela

| Vitrine | Meu perfil |
|---|---|
| ![Vitrine](docs/img/home.png) | ![Perfil](docs/img/perfil.png) |

| Testes automatizados | Cobertura (caixa-branca) |
|---|---|
| ![Testes](docs/img/testes.png) | ![Cobertura](docs/img/cobertura.png) |

## Como rodar

### Windows (recomendado)

1. Baixe o `FGC-v1.0-windows.zip` na aba **[Releases](../../releases)** e extraia.
2. Dê dois cliques em **`FGC.exe`**.
   Na primeira vez ele prepara o Python portátil (precisa de internet só nessa vez). Depois funciona sem internet.
3. Se o `FGC.exe` for bloqueado pelo Windows ou pelo antivírus, use **`ABRIR_FGC.bat`**.

### Pelo código-fonte

```bash
git clone https://github.com/SEU-USUARIO/fgc-free-game-center.git
cd fgc-free-game-center
pip install -r requirements.txt
python app.py        # abre http://127.0.0.1:5000
```

### Jogos de exemplo

Os jogos de exemplo **não** estão neste repositório (cada um tem a sua própria licença). Para ter a vitrine preenchida, coloque os `.zip` na pasta `jogos_exemplo/`, sem extrair e sem renomear. O FGC os carrega ao iniciar. Veja `jogos_exemplo/LEIA-ME.txt` para dar uma capa a cada jogo.

## Testes e qualidade

O projeto tem um **plano de testes** (estratégia por nível, matriz de rastreabilidade requisito × caso de teste, critérios de entrada, saída e aprovação) e **20 testes automatizados**.

| Nível | O que cobre | Técnica |
|---|---|---|
| Unidade | Funções de validação (senha, e-mail, arquivo, título, categoria) | Caixa-branca, valor-limite, cobertura de ramos |
| Integração | Rotas, banco SQLite e arquivos enviados | Cliente de testes do Flask |
| Validação | Regras de negócio com entradas válidas e inválidas | Caixa-preta, classes de equivalência |
| Sistema | Fluxo completo: cadastrar, entrar, publicar, buscar, baixar e retirar | E2E |

```bash
python -m pytest -v                                      # roda os testes
python -m pytest --cov=validacoes --cov-branch           # cobertura de ramos
```

No Windows, o **`rodar_testes.bat`** roda tudo e abre o relatório visual de cobertura. O **`DEMO_FGC.bat`** abre o site com o rastro do código no console.

## Regras de negócio

| ID | Regra |
|---|---|
| RN01 | O e-mail é único por conta. |
| RN02 | Senha com no mínimo 8 caracteres, com maiúscula, minúscula, número e caractere especial. |
| RN03 | O upload aceita somente arquivos `.zip`. |
| RN04 | Tamanho máximo do arquivo: 100 MB. |
| RN05 | O título do jogo é obrigatório. |
| RN06 | Só usuários autenticados publicam; listar e baixar é livre. |
| RN07 | Todos os jogos são gratuitos. |
| RN08 | O e-mail precisa ser de um provedor aceito (Gmail, Outlook, Hotmail, iCloud, Proton, Tuta). |

## Estrutura do projeto

```
.
├── app.py                  # servidor Flask: rotas, banco SQLite e regras do site
├── validacoes.py           # regras de negócio (e-mail, senha, arquivo, título, categoria)
├── capas.py                # capa do jogo a partir de imagem dentro do .zip
├── exemplos.py             # carga dos jogos de exemplo
├── rastro.py               # modo demonstração
├── templates/              # páginas HTML (Jinja2)
├── static/                 # CSS, fontes, ícones e capas
├── tests/                  # testes automatizados (pytest)
├── tools/                  # scripts auxiliares e launcher em C (Windows)
├── docs/                   # plano de testes, pré-projeto e imagens
├── ABRIR_FGC.bat           # inicializador (prepara o Python portátil na 1ª vez)
├── DEMO_FGC.bat            # modo demonstração
└── rodar_testes.bat        # testes + relatório de cobertura
```

## Decisões técnicas

- **Flask + SQLite**: leves, sem servidor de banco para instalar, ideais para rodar em qualquer computador e em pendrive.
- **Regras de validação em funções separadas** (`validacoes.py`): ficam fáceis de testar sozinhas, o que permite os testes de unidade e a medição de cobertura.
- **Senhas com hash**, **SQL parametrizado** (contra injeção de SQL) e *autoescape* do Jinja2 (contra XSS).
- **Imagens do `.zip` lidas com limites** (tipo conferido pelos bytes, até 4 MB, nada é executado), e **só o dono** pode retirar um jogo.
- **Launcher em C** (`tools/launcher`): liga o servidor em segundo plano, abre o site em janela própria e encerra tudo ao fechar.

## Limitações conhecidas

- O e-mail só é validado por formato e provedor: **não há confirmação** de que a caixa existe (isso exigiria envio de e-mail e internet).
- O upload é validado por extensão e tamanho: **não há verificação de vírus** nem moderação de conteúdo.
- Usa o servidor de desenvolvimento do Flask e foi pensado para **uso local**, não para a internet pública.

## Ideias para o futuro

- Favoritos e avaliações; capa personalizada enviada com o jogo.
- Print automático para jogos de navegador (HTML).
- Confirmação de e-mail e moderação de conteúdo.
- Publicação em servidor, com banco de dados e armazenamento de arquivos na nuvem.

## Documentação

- 📄 [Estratégia e Plano de Testes](docs/Estrategia_e_Plano_de_Testes_FGC.pdf)
- 📄 [Pré-projeto](docs/Pre-projeto_FGC.pdf)
- 📝 [Histórico de mudanças (CHANGELOG)](CHANGELOG.md): inclui as mudanças de escopo feitas depois do plano.

## Autoria e créditos

- **Ideia e desenvolvimento:** Jorge Andrade Marcelino Fernandes.
- **Equipe da disciplina (planejamento e testes):** Davi, Layo e Renan.
- **Desenvolvimento com apoio de IA:** parte do código, dos testes e da documentação foi produzida com a ajuda do assistente **Claude (Anthropic)**; as decisões de produto, a revisão e os testes foram feitos pela equipe.
- **Fonte** [Pixelify Sans](https://fonts.google.com/specimen/Pixelify+Sans) (licença OFL), incluída em `static/fonts/`.
- **Jogos de exemplo** (não incluídos aqui), projetos de terceiros com licenças próprias:
  [Teeworlds](https://teeworlds.com), [OpenTTD](https://www.openttd.org), [Luanti](https://www.luanti.org), [Mindustry](https://anuke.itch.io/mindustry) e a [Coleção de Puzzles de Simon Tatham](https://www.chiark.greenend.org.uk/~sgtatham/puzzles/).

## Licença

Código sob a licença **MIT**: veja [LICENSE](LICENSE).

---

## English summary

**FGC – Free Game Center** is a local, offline-capable web catalog of free games built with **Python, Flask and SQLite**. Users sign up, upload games as `.zip` files (up to 100 MB) and visitors can browse a storefront-style showcase, filter by category, search and download. It ships with a Windows launcher that runs from a USB stick, **20 automated tests (pytest)** and a documented test plan with requirement-to-test traceability. Built for a Software Quality Assurance course at IBMR (Brazil), it covers unit, integration, validation and end-to-end testing, black-box and white-box techniques, and branch coverage (100% on validation rules).
