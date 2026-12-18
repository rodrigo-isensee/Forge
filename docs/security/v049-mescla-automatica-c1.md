---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c1
commit: 8e777c5598c86c34823a0a1a648f6b45a33b1cf3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049-mescla-automatica-c1 (E1.2710, PR 1584)

Gatilhos: controle do Forge (portão do merge em `bin/forge-fechar`), regra com ID (`R-FLUXO`, a ordem FECHAR-SEM-AUTO-MERGE, decisão D2 do dono).

Afrouxamento real: não. A opção `--disparo` só acrescenta paradas (`die`) antes da cadeia de sempre. Sem ela, nada muda (`bin/forge-fechar:2670`). Nada dispara a opção sozinho neste corte: quem roda o `forge-fechar` segue sendo o `tech-lead`, à mão.

## Requisitos da lista de ataques (E1.2575) neste corte
Base: `docs/security/ataques-mescla-automatica-develop.md` (branch `melhoria/v049-mescla-automatica-develop`, commit 2c62d5ad).
- **RB1:** cumprido. O 3c fica dentro do `forge-fechar` e não mescla nada. Quem mescla é a cadeia inteira, presa ao head (`test_pr_elegivel_mescla_pela_cadeia_completa_presa_ao_head`). Não há `--auto` nem merge por workflow.
- **RB4:** cumprido para o diff, o rótulo e o título.
  - O diff vem de `git diff --no-renames` desde o merge-base até o head remoto conferido (`bin/forge-fechar:2620-2628`).
  - Ele é comparado com `PROTEGIDOS` mais `MANUAIS_AUTOMATICO`. A lista extra (`:2605`) traz a lista inteira do RB4: `.github/`, `hooks/`, `.claude-plugin/`, `bin/forge-fechar`, `scripts/promover-homolog.py`, `tests/config.json`, `docs/regras/`, `docs/security/aceites/`.
  - `PROTEGIDOS` sai da catraca carregada do diretório do próprio script, com o blob conferido contra a origin/develop (`:507`, `:556`). O PR não consegue encolher a lista que o julga.
  - Rótulo aplicado: `:2617`. Título: `:2615`.
  - Testes: `test_arquivo_do_portao_vai_ao_manual_mesmo_com_o_rotulo` (19 caminhos), `test_renomear_arquivo_do_portao_tambem_para`, `test_titulo_com_afrouxa_regra_para_mesmo_com_o_rotulo` e `test_rotulo_afrouxa_regra_para`.
  - O caso "a catraca pede o rótulo" fica fechado por duas vias. Sem o rótulo, a catraca não fica verde e a cadeia não mescla. Com o rótulo, o 3c para.
- **RB8:**
  - Recusa branch fora de `melhoria/*` (`:333`), rascunho, fork e bot, pelo login e pelo `is_bot` (`:2611-2614`).
  - Recusa a combinação com `--promover`, `--lote`, `--laco`, `--corte`, `--limpar` e `--esperar-rotulo` (`:300`).
  - O destino só pode ser `origin/develop` (`:327-331`).
  - Autor nulo vira `null` e para, ou seja, falha fechada.
  - Toda leitura que falha para sem merge (`:2609`, `:2616`, `:2628`).
- **Fora deste corte, listados no corpo do PR:** RB2 (a parte do `workflow_dispatch`), RB3, RB5, RB6, RB7, RB10, RB11 e RB12.
  - O 3c roda antes das esperas (checks, rótulo, pareceres, 6b). Por isso, no 2º corte, a releitura do RB3 no instante do merge é obrigatória. A conferência de hoje não a substitui.
  - Esses requisitos voltam a ser bloqueantes no PR do disparo.

## Catraca, rótulo do dono e a marca no corpo
- **A catraca não deveria cobrar o rótulo neste PR.** `bin/forge-fechar` não está em `PROTEGIDOS` (`tests/catraca.py:48-52`), e a lista do RB4 o põe só no merge manual, não no rótulo. Este corte também não afrouxa nada.
  - Uma mudança no `forge-fechar` só passa a valer depois do merge. Até lá roda a cópia byte a byte da develop (FECHAR-NUNCA-AUTO, `bin/forge-fechar:545-554`). Um PR não consegue pular a conferência que ele mesmo traz.
  - O afrouxamento real da ordem FECHAR-SEM-AUTO-MERGE vem no 2º corte, com o disparo. Pôr `bin/forge-fechar` em `PROTEGIDOS` naquele PR é decisão do dono (`R-DECISAO`, `R-CONFORMIDADE`).
- **O corpo do PR está impreciso.** Ele diz que "`bin/forge-fechar` é arquivo protegido e o dono aplica o rótulo". Também marca a caixa "Rótulo `afrouxa-regra` pedido ao dono", que só vale quando há afrouxamento.
  - Não é furo: a caixa marcada só torna o caminho mais estrito. Pelo RB3, um rótulo pedido manda o PR ao merge manual.
  - Mesmo assim, vale corrigir o texto (caixa desmarcada ou frase ajustada). Assim o dono não aplica um rótulo sem necessidade, nem lê que ali há um afrouxamento. Dono: `tech-lead`.
- O PR está em rascunho (`isDraft: true`, lido em 2026-12-18). Com `--disparo`, o próprio 3c o recusaria. Pelo caminho manual, o rascunho também barra o merge.

## Achados
- A1 (recomendado) bin/forge-fechar:2610 · não explorável: o autor controla o título e basta omitir a marca; o rótulo e o diff seguem valendo. O `read` só pega a 1ª linha da leitura, então um título com quebra de linha esconde o `afrouxa-regra` da 2ª linha. Correção: testar o título no próprio `--jq`.

## Sondas

## Detalhe dos achados
- **A1:**
  - Evidência: `bin/forge-fechar:2608-2615`. Reproduzido com o `gh` falso de `tests/test_fechar.py`: a leitura `false false autor false feat: b` seguida de uma linha com `[afrouxa-regra: R-QA]` sai com rc=0, "é elegível" e o merge. O controle, numa linha só, sai com rc=1.
  - Caminho: não há atacante com ganho. Quem escreve o título decide se põe a marca, e o RB4 se apoia no rótulo e na lista de arquivos, que não dependem dela. Não verifiquei se o GitHub aceita quebra de linha no título: isso exigiria uma sonda remota, que fica fora do escopo.
  - Severidade: baixa. Esforço: P.
  - Correção mínima: mandar o booleano no `--jq` (`(.title | test("afrouxa-regra"; "i"))`) no lugar do título cru, ou ler com `-d ''`. Dono: `devops-engineer`.

## Riscos aceitos e ferramentas
- Riscos aceitos: nenhum.
- Risco residual do dono, que já consta na lista E1.2575: a mesma conta serve aos agentes e à `dona` (ADR 0019).
- Suíte: CI do PR no head 8e777c55, todo verde, menos os checks que esperam o parecer (`gh pr checks 1584`). Rodei localmente o teste novo de abuso (`tests.test_fechar_automatico`: 14 testes, OK) e a sonda do A1, com o `gh` falso.
- Ferramentas: só leitura de código, `git` e `grep`. Não rodei `gitleaks`, `zizmor` nem `actionlint`: o PR não toca workflow nem segredo.
