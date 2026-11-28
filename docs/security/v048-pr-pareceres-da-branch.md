---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-pr-pareceres-da-branch
commit: b171fa4e2e664cf7a4b730da78e83d3ff8bcef2b
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048, FORGE-CHECK-PARECER-POR-BRANCH (E14.71)

1ª rodada completa no head b171fa4e (base develop adc1d8b0). Diff lido inteiro: `bin/forge-check` (`branch_do_pr`, `branch_dos_pareceres` e as duas chamadas no `pr_da_cli`), o fragmento do changelog, `tests/test_pr_pareceres_da_branch.py` e os quatro arquivos de mutantes.

Gatilhos: controle do Forge (bin/forge-check, portão de pareceres do `forge-check pr`)

## Resumo
O caminho de ataque central do brief não abre: um PR que traz no diff um parecer com `branch:` forjado para outra branch (a de um item aprovado e já mesclado) não se aprova. O filtro por branch é mais estreito que a regra anterior (sem branch valia o parecer mais recente do pedido), o parecer forjado diverge do legítimo (FC-PR-PARECER-FORJADO) e o parecer alheio continua desatualizado pelo código do próprio PR. Dois valores, `branch:` vazio, base do fluxo, arquivo fora das pastas de parecer, base ausente e git que falha voltam à regra anterior; duas branches no sha seguem com a falha fechada. A catraca do CI não muda: ela chama o `cmd_pr` com o `headRefName` do evento, sem passar pelo `pr_da_cli`. O `checks_do_head` e o `tamanho_do_pr`, que antes não rodavam sem branch, agora rodam: ficaram mais estritos.

O que reprova: no modo HEAD solto, a branch tirada dos pareceres passa a decidir a base develop no `pr`, mas o `revalida:` do `parecer delta` segue com o diff literal. Isso quebra a fonte única pr × delta (A1 E34.10), e a suíte do CI fica vermelha nesse teste.

## Achados
- A1 (bloqueante) bin/forge-check:1692 · no HEAD solto, branch_do_pr dá a base develop ao pr, mas o revalida do parecer delta (bin/forge-check:4206) chama base_sem_flag_do_pr sem branch e lê o diff literal: a fonte única pr × delta (A1 E34.10) diverge, e test_meta85_revalida.py:81 fica vermelho no CI e local
- A2 (recomendado) bin/forge-check:1754 · o branch: devolvido vem do texto do parecer e não passa por validação de nome de branch; chega como argumento posicional a gh pr view (linhas 1602, 1650, 10074), e um valor com hífen inicial vira opção do gh. Antes, a branch vinha só de refs do git

## Sondas
- S1 · python3 -m unittest tests.test_meta85_revalida.RevalidaSoQuemBarrou.test_fora_da_branch_de_trabalho_revalida_pelo_diff_literal · espera: OK (como na develop adc1d8b0) · obtido: FAIL no head b171fa4e: pr sem `docs/reviews/p1.md: commit: desatualizado`, só a linha da conferência

## Detalhe dos achados
**A1.** Evidência: `bin/forge-check:1692-1693` (`branch_do_pr` passado ao `base_sem_flag_do_pr`) e `bin/forge-check:4206` (`base_sem_flag_do_pr(raiz, ate, None, base)`, sem a branch). A docstring do `base_sem_flag_do_pr` (`bin/forge-check:1657`) diz que ele é a fonte única do `pr_da_cli` e do `revalida:`. CI do head: job `suíte (python 3.12, parte 2/5)` do run 46185427575 falha em `tests/test_meta85_revalida.py:81`, e a S1 reproduz isso localmente (na develop o teste passa). Caminho: no HEAD solto, com o código vindo da develop depois do parecer, o `pr` aceita o parecer (base simulada) e o `parecer delta` manda revalidar (diff literal). Hoje a divergência vai para o lado conservador (revalida a mais), mas o par era uma mitigação de segurança de propósito: o veredito que o autor lê no delta tem de ser o do portão. E o teste que a protegia passou a reprovar sem decisão registrada. Severidade: média (controle do Forge com o CI vermelho; sem bypass provado). Correção mínima: (1) o `revalida:` do `parecer delta` passa a usar a mesma `branch_do_pr` (com o `pedido` do frontmatter do parecer e a mesma base) ao chamar `base_sem_flag_do_pr`, para que a fonte volte a ser uma só; (2) o caso de `tests/test_meta85_revalida.py:73-83` é reescrito para a regra nova: HEAD solto com o `branch:` único no diff simula a base nos dois comandos; HEAD solto sem parecer do pedido no diff (ou com dois valores) segue no diff literal nos dois. O motivo da mudança do teste vai na mensagem do commit. Esforço: P. Dono: o autor do PR (dono de `bin/forge-check`).

**A2.** Evidência: `bin/forge-check:1751-1754` aceita qualquer texto não vazio do `branch:`, e o `ler_frontmatter` (`bin/forge-check:258`) não valida formato. O valor segue para `checks_do_head` (`gh pr view <branch>`, linha 1602), `ci_verde_no_head` (1650), `pr_da_branch` (10074) e `pareceres.pr_aberto` (`gh pr list --head <branch>`). Sonda local (fora do bloco, porque não prova bloqueante): um par de pareceres com `branch: --repo=x/y` no diff faz `branch_do_pr` devolver `--repo=x/y`. Caminho: quem escreve na branch põe no parecer um `branch:` que o gh lê como opção. Os comandos são só de leitura, e o resultado só conta com `headRefOid` igual ao sha, então não achei ganho; por isso é recomendação, não vulnerabilidade. Mesmo assim, é a primeira vez que a branch do portão sai de conteúdo do diff, não de uma ref. Severidade: baixa. Correção mínima: em `branch_dos_pareceres`, devolver o valor só se ele passar por `git check-ref-format --branch` (ou casar com `[A-Za-z0-9][A-Za-z0-9._/-]*` e não começar com `origin/` nem `refs/`); se não passar, None (a regra de hoje). Um teste com `--repo=x/y` e com `origin/develop` no `branch:`. Esforço: P. Dono: o autor do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Testes rodados localmente: `tests.test_pr_pareceres_da_branch`, `tests.test_forge_check_base_igual.JuncaoSemBase` e `tests.test_forge.ConferenciaPresaAoHead` (20 testes, OK); `tests.test_meta85_revalida` (1 falha, a S1). Sondas próprias (repositório temporário, fora da árvore): o `branch:` forjado para a branch mesclada reprova pelos dois caminhos (`--base develop` e sem `--base`), com divergentes e desatualizado. CI do head b171fa4e (PR #978, rascunho): suíte parte 2/5 vermelha (A1); as partes 1 e 4 ainda não tinham terminado nesta leitura; catraca e catraca (conferência) esperam os pareceres. Varredura de segredos e de workflows não se aplica: o diff não toca workflow nem configuração.
