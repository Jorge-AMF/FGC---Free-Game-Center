# Histórico de mudanças

Todas as mudanças importantes do FGC ficam registradas aqui.

## [1.2.1] – Dezembro de 2026

### Corrigido
- **BUG-001 (crítico):** as rotas da biblioteca local (`/biblioteca`, `/pasta`, `/instalar`, `/jogar`, `/local` e `/desinstalar`) funcionavam sem login. Agora redirecionam para o login. Encontrado pelo caso CT27 e corrigido com a função `exige_login` em `app.py`.
- Novo teste automatizado: `TestControleAcessoBiblioteca` (CT27).

## [1.0.0] – Novembro de 2026

### Planejado (Entrega 1 – outubro de 2026)
- Requisitos RF01 a RF05: cadastro, login, publicar jogo, listar/buscar e baixar.
- Regras de negócio RN01 a RN07.
- Plano de testes com 15 casos (CT01 a CT15), matriz de rastreabilidade e critérios de saída.
- Documento: `docs/Estrategia_e_Plano_de_Testes_FGC.pdf`.

### Mudanças de escopo (depois do plano)
| Mudança | Tipo | Impacto nos testes |
|---|---|---|
| **RN02** alterada: senha de no mínimo **8** caracteres, com maiúscula, minúscula, número e caractere especial (antes: 6 caracteres) | Requisito alterado | CT03 passa a testar 7 × 8 caracteres e os 4 tipos de caractere; usuário de teste passa a ser `teste1@gmail.com` / `Senha@123` |
| **RN08** nova: e-mail de provedores aceitos (Gmail, Outlook, Hotmail, iCloud, Proton, Tuta) | Requisito novo | CT19 (classes de equivalência: provedor aceito × não aceito) |
| Abas de **categorias** (extensão do RF04) | Funcionalidade nova | CT16 |
| **Perfil** com lista dos jogos e botão **Retirar** (o plano deixava exclusão fora do escopo) | Funcionalidade nova | CT17 |
| **Capa** do jogo: imagem de dentro do `.zip` ou capa automática | Funcionalidade nova | CT18 |
| Roda de destaques, campo "criado por", jogos de exemplo | Interface | Verificação manual |
| Launcher `FGC.exe`, Python portátil e modo demonstração | Distribuição / apoio | Verificação manual |

### Testes
- 20 testes automatizados (pytest), com 100% de cobertura de ramos nas regras de validação.
