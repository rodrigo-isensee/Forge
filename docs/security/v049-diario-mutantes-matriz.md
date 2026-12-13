---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-matriz
commit: 9bf5dc2c58d9e9420e1ffdab71e37de626fedf5b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049-diario-mutantes-matriz (E1.1785, PR 1433)

Gatilhos: workflow do GitHub (`.github/workflows/diario.yml`), entrada `PARTE` pelo ambiente no programa do passo.

## O que mudou
Intervalo `45d1c8ef..9bf5dc2c`: o job `mutantes` do `diario.yml:88` vira matriz `parte: [1, 2, 3]` (`:92-95`), com `PARTE: ${{ matrix.parte }}` no `env:` do passo (`:106-107`) e o filtro `pos % 3 != parte` sobre a fatia do dia (`:122-129`). Mais `tests/test_diario_mutantes_matriz.py`, o ajuste de `tests/test_suite_partes.py:830-833` (tira a `PARTE` herdada da suíte), a spec de mutantes e o fragmento do changelog.

## Conferido
- **Sem injeção de expressão:** `matrix.parte` é lista literal do próprio arquivo; chega ao `run` só pelo `env:` (nunca interpolado no script) e é lido com conversão para inteiro (`:122`). O `workflow_dispatch` não tem `inputs`; o `schedule` roda o arquivo da branch padrão. Quem controlaria `PARTE` já editaria o workflow.
- **Permissões e credenciais intactas:** o diff não toca `permissions:` (`contents: read` no topo, `:13-14`), `persist-credentials: false` (`:101`), o `ref: develop`, ações fixadas por SHA nem o job `cartao`, o único com escrita (só `issues: write`, `:150-152`).
- **Portão mantido (falha fechada):** `exit "$ruim"` e o `ruim=1` por mutante vivo seguem (`:140-142`), sem `continue-on-error` (`test_exit_um_com_mutante_vivo`); `fail-fast: false` deixa as 3 partes reportarem; com a matriz, `needs.mutantes.result` vira falha se qualquer parte falhar, e o `cartao` (`:147`) segue abrindo a issue. Valor de `PARTE` não inteiro derruba o programa e, no shell padrão do passo (com `-e`), o passo.
- **Cobertura da fatia:** sondado localmente sobre o programa extraído do passo: as 3 partes são disjuntas (20, 19 e 19 specs hoje) e a parte 1 sem `PARTE` é idêntica à com `PARTE=1`; o ciclo de 30 dias (`:125`) não mudou.
- **Custo (`R-CUSTO`):** repositório público, minutos de runner sem cobrança; o total de trabalho é o mesmo, dividido em 3 jobs.

## Achados
- A1 (recomendado) .github/workflows/diario.yml:122 · não explorável: PARTE vem só da matriz literal; ainda assim PARTE fora de 1..3 (4, 0, -1) dá fatia vazia e o job verde sem rodar mutante (sondado: rc 0, 0 linhas). Correção mínima: recusar parte fora de range(3) com saída 1.

## Detalhe dos achados
A1: evidência `diario.yml:122` e `:128`; sem caminho de ataque (nenhuma entrada externa define `PARTE`; quem muda a matriz muda o workflow inteiro), por isso `não explorável:` e não bloqueia. O risco é de manutenção: aumentar a matriz para 4 partes sem trocar o `% 3` daria uma parte sempre verde e vazia, um controle que passa sem trabalhar. Severidade baixa. Correção mínima: depois da linha 122, `if parte not in range(3): raise SystemExit("PARTE fora de 1..3")`. Esforço P. Dono: `devops-engineer`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 9bf5dc2c verde (run 49090640766, `headSha` 9bf5dc2c, conclusão success: suíte 3.12 partes 1-10, bateria pareceres, passos, python 3.14, verificações longas, instalação 3.14, teto de pulados, árvore já provada; run 49090640762 catraca conferência success); só `bateria (espera parecer)` e `catraca (espera rótulo)` aguardam este parecer e o rótulo do dono. Prova local do autor conferida: `.forge/run/afetados-3.14.log` na cópia do autor tem `head=9bf5dc2c...`, cabeçalhos de processo e o resumo do executor oficial (2048 testes, OK, rc=0); o 3.12 está ausente na estação e é provado pelo CI.
- ci: 9bf5dc2c58d9e9420e1ffdab71e37de626fedf5b verde

Ferramentas: leitura do diff e do job inteiro; `tests.test_diario_mutantes_matriz` e `tests.test_suite_partes.FiacaoDoCI` locais no 9bf5dc2c com `PARTE=5` herdada no ambiente (23 testes OK, prova a correção do E1.1780); sonda da fatia com `PARTE` em 1, 2, 3, 4, 0, -1 e não inteiro. Faltaram no ambiente as ferramentas de varredura de workflow e de segredo (lacuna registrada; o diff não traz segredo, ação nova nem permissão nova).
