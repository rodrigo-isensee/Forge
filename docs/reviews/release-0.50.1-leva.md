---
tipo: review
contrato: 1
pedido: release-0.50.1
branch: melhoria/v049-release-0.50.1b
commit: f9b6d761d4499920f16af13140b988d053425b01
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: release-0.50.1, leva da 0.50.1 contra a main (E2.1)

Arquivo próprio da leva: `docs/reviews/release-0.50.1.md` é o parecer da marca (E1.2, PR 1565) e fica como está.

## Escopo lido
- Commit revisado: bf60c81c, a junção do PR 1565 (marca da 0.50.1) na `develop`, o `Revisar-sha` do brief.
- Intervalo `origin/main..bf60c81c` (a `main` em 0.50.0, 9efc09eb): 17 commits de primeiro pai: o merge do #1549 (só os quatro pareceres da leva da 0.50.0, +179, nenhum código), os 15 merges da tabela do PR 1565 e a junção da marca; 114 arquivos, +4971 e -218, dos quais 21 fora de `tests/`, `docs/` e `changelog.d/` (+345 e -77).
- A árvore de bf60c81c é a do head do PR 1565 no merge (2b8111fa; árvore `694bf3d0` nas duas): a junção não resolveu conflito nem mudou o patch. 2b8111fa = 4d1093e7 (revisado na E1.2) mais os três pareceres da marca.
- Lidos no diff contra a `main`, por inteiro: `bin/forge-check` (`repositorio_do_brief`, `ref_da_branch`, `mesmo_repositorio`, `copia_fora_do_sha`, `molde_da_copia_do_parecer`, `copia_no_sha`, a forma `raiz` do G-5 e a linha do scratchpad), `bin/forge-testes`, `bin/forge-copia`, `bin/forge-atualizar`, `hooks/segundo_plano.py`, `scripts/jarvis`, `scripts/promover-homolog.py`, `scripts/varredura-divida.py` e as linhas mudadas de `agents/`, `skills/` e `README.md`. Os testes de cada item foram julgados no portão dele; aqui, o conjunto.

## Checklist
1. Escopo: os 15 PRs da tabela do PR 1565 batem com os 15 merges de `git log --first-parent dac4e3ba..4e6ad767`; a ordem do dono de 16/12 16:16 ("promova a versão") corta a versão em 4e6ad767, e nada de fora entra.
2. Regras e ADRs: `tests/config.json` não muda; nenhum `--no-verify` nem `--force` novo; nenhum workflow tocado e nada que custe dinheiro (`R-CUSTO`). Devops (E2.3) e segurança (E2.4) cobrem os controles; cito, sem refazer.
3. Consistência entre os itens: os três itens no `bin/forge-check` (#1547, #1550, #1558) não se sobrepõem em função: o #1550 decide o repositório na geração (`mesmo_repositorio` e `repo_de_codigo`), o #1558 o relê no selo (`repositorio_do_brief`, a mesma validação `repositorio_do_codigo`), e o #1547 só acrescenta a linha do scratchpad, com a pasta pela forma fechada do G-5. A forma `raiz` do G-5 passa a exigir `/` ou `~` no início; os chamadores dela (`corpo_do_pr`, `pasta_fora_do_clone`, `provas_do_pq`, a cópia do brief) passam caminho absoluto, e nada relativo dependia da forma antiga. Os dois itens no `scripts/jarvis` e no `bin/forge-copia` (#1556) seguem o padrão da limpeza ao fechar: `python3 -I`, teto, a falha só avisa.
4. Erros: o selo falha fechado com `Repositório:` inválido, divergente ou sem a linha da cópia (`corrigir_derivados` devolve o motivo, sem os shas da raiz); o `forge atualizar` para antes de mexer na `develop` e no plugin, com rc 1 e os dois caminhos; o `promover-homolog` passa a parar no frontmatter com erro em `contrato: 0`; o `segundo_plano` segue de falha aberta, fora do `hooks.json`. A URL na recusa do `forge-copia base` sai sem credencial.
7. Testes: cada item trouxe os seus, e o `forge-testes` mapeia os módulos novos (`test_promover_homolog`, `test_brief_scratchpad_proprio`, `test_repo_codigo_brief`, `test_selo_repositorio`, `test_jarvis_base_abertura`); a suíte inteira do head do PR 1565 rodou no CI (abaixo). `shellcheck scripts/jarvis`: sem saída, rc 0.
9. Commits: um merge por PR, cada fragmento juntado na marca; 0.50.1 nos dois manifestos, 15 entradas na seção `[0.50.1]` do `CHANGELOG.md`, `changelog.d/` só com o `README.md`.

## Regras afrouxadas da leva (tabela do corpo do PR 1565)
Cinco PRs com o rótulo `afrouxa-regra`, relidos com `gh pr view` nos 17 merges do intervalo: #1547, #1550, #1552, #1558 e #1561, nenhum outro (o #1549 e o #1565 também sem o rótulo). Os PRs sem rótulo que tocam `bin/`, `hooks/`, `scripts/` ou `agents/` (#1540, #1542, #1556, #1557, #1560, #1562) passaram na catraca do próprio PR. A última coluna é a leitura desta E2.1, do diff de cada um contra a `main`.

| PR | Arquivo de controle tocado | Declarado no PR | Afrouxou de fato | Lido no diff (E2.1) |
|---|---|---|---|---|
| #1558 | `bin/forge-check`, `bin/forge-testes` | sem afrouxamento real (catraca) | nenhuma (aperta) | confere: sem `Repositório:`, os shas saem da raiz como antes; com ela, validada como o `--codigo-em`, e qualquer divergência da cópia no corpo reprova |
| #1550 | `bin/forge-check`, `bin/forge-testes` | sem afrouxamento real (catraca); rótulo por mudar `bin/forge-check` (R-CONFORMIDADE) | nenhuma | confere: a linha `Repositório de código:` do pedido vale como o `--codigo-em`, pela mesma validação; a que aponta o próprio repositório não muda nada |
| #1547 | `bin/forge-check`, `bin/forge-testes` | sem afrouxamento real (catraca) | nenhuma | confere: só acrescenta a linha do scratchpad, e só com a pasta na forma fechada |
| #1552 | `tests/test_cobertura_por_operando.py` | sem afrouxamento real: saem só os 2 tetos de relógio | nenhuma regra; o teste perde 2 asserções de tempo | confere: -5 linhas, só o `import time` e os dois `assertLess(..., 20)`; a contagem de chamadas que prova janela e cache fica |
| #1561 | `docs/avaliacoes/auditoria-testes-2611-remocoes.md` | sem afrouxamento real: nenhum teste removido | nenhuma | confere: só documentos (a lista é pergunta ao dono, `R-DECISAO`), nenhum teste tocado |

Os afrouxamentos reais para o título e o corpo do PR da `main` (E3.2): nenhum. A tabela vai como está, com a coluna "Afrouxou de fato".

## Revalidação (E3.16, PR 1567)
- Delta lido: `forge-check parecer delta docs/reviews/release-0.50.1-leva.md`, intervalo f87345ca..f9b6d761, sem o que veio da `develop`: "delta: nenhum arquivo do domínio mudou".
- f9b6d761 é o merge da `develop` (3e8b0dea, a junção do PR 1570) sobre d16288d5: `git show --remerge-diff f9b6d761` vazio (merge limpo, nenhum conflito resolvido à mão), e `git diff 3e8b0dea f9b6d761` traz só os quatro pareceres da leva (`docs/devops/`, `docs/qa/`, `docs/reviews/`, `docs/security/`). Nenhum código da leva mudou; o código novo do merge é o do PR 1570, que passou pelos portões dele (E3.11 a E3.13).
- O julgamento da leva acima segue como estava; o `commit:` passa ao head do PR 1567 para o PARECER-LE-O-CI.

## Achados
- A1 (recomendado) bin/forge_disco.py:31 · o A1 da leva da 0.50.0 segue: `tamanho_da_copia` e `cabe_na_meta` continuam sem chamador na 0.50.1 (o C4 do COPIA-LEVE-DISCO, #1556, usa só o `base --atualizar`); conferir no cartão que a medida ganha o chamador ou sai.

## Parecer
Aprovado. A leva faz o que os 15 itens pediram, sem conflito na junção, e a tabela das regras afrouxadas bate com os rótulos e com o diff de cada item contra a `main`: nenhum afrouxamento real. O A1 é recomendado (`R-REVIEW`) e não volta ao autor.

- ci: f9b6d761d4499920f16af13140b988d053425b01 verde
`gh pr checks 1567` no head f9b6d761 (runs 50067182228 e 50067182094, `pull_request`, success): suíte 10/10, instalação, mutação (lista e specs do diff), bateria (passos, pareceres, verificações longas, python 3.14), teto de pulados, árvore já provada, catraca e catraca (conferência), todos em pass.
