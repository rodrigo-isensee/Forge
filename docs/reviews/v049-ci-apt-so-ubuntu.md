---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ci-apt-so-ubuntu
commit: bd53cb5d8688e169dacb6f9767495c984704c5a2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1718), PR 1422, apt-get update do passo do uutils lê só as fontes do Ubuntu

## Rodada 1 (E1.1718, head bd53cb5d)
Escopo: diff `13b03f58..bd53cb5d`, 1 commit (`bd53cb5d`), 3 arquivos: `.github/workflows/ci.yml` (+6/-2, as duas ocorrências do passo do uutils), `tests/test_ci_workflow.py` (+82, classe `AptDoUutilsSoUbuntu`, 6 testes) e o fragmento `changelog.d/v049-ci-apt-so-ubuntu.md`. Tamanho dentro do teto (H1): 2 linhas de código. Classe C pelo `forge-check pr` (ci.yml protegido da catraca); `gh pr view 1422 --json headRefOid` deu `bd53cb5d`, sem commit depois.

- ci: bd53cb5d8688e169dacb6f9767495c984704c5a2 verde
  - Run 49035205034 (headSha bd53cb5d): suíte 1 a 10, verificações longas, passos, python 3.14, instalação, teto de pulados, árvore provada, `bateria (suíte verde, falta parecer)`, `catraca (conferência)` e `catraca (conferência verde, falta rótulo)` todos `pass`. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
  - Prova viva: o log da `suíte (python 3.12, parte 2/10)` mostra o passo rodando o update com `-o Dir::Etc::sourcelist=/etc/apt/sources.list.d/ubuntu.sources -o Dir::Etc::sourceparts=/dev/null` no runner ubuntu-26.04 (deb822), com `set -euo pipefail` e o job verde: o update, a instalação dos pacotes e o `env -a` passaram com as fontes restritas.
- Testes afetados: `python3 -m unittest tests.test_ci_workflow.AptDoUutilsSoUbuntu` dá `Ran 6 tests`, `OK`.
- Mutantes: o diff não muda linha de guarda (`if`, `||`, `&&`, `exit`); a troca é só no argumento do update, e o ramo de falha (update com rc 100 reprova o passo antes da instalação) tem teste de comportamento (`test_a1_update_que_falha_reprova_o_passo`). Sem spec, sem falta.
- Leitura:
  - Sem afrouxamento real: o `set -euo pipefail` segue antes do update; a instalação dos dois pacotes e as conferências do `env` (`-a`, `--version`) ficam iguais; só sai do update a leitura de repositórios de terceiros do runner, que o passo não usa.
  - Os testes executam o `run` extraído do ci.yml com `sudo` e `apt-get` falsos, ambiente limpo (PATH próprio, HOME e RUNNER_TEMP temporários). A3 (ausência de URL ou repositório novo) e A4 (conferências presentes) leem texto, coerente com o alvo de cada um; o comportamento vem dos outros.
  - `test_duas_ocorrencias` afirma o mínimo de itens (2) do que percorre, e A2 prende as duas ocorrências iguais.
  - O update com `sourceparts=/dev/null` descarta as listas de terceiros do cache; nenhum passo seguinte dos dois jobs usa apt, então não há efeito colateral.
- Item do Entregar (E1.1686, cartão SIMPLIFICA-CI, ideia CI-APT-MICROSOFT-403) bate com o commit. O rótulo afrouxa-regra é do dono; este parecer não o substitui.
- Pipeline: o parecer do `devops-engineer` cobre o ci.yml e a segurança é do `security-engineer` (R-REVIEW, R-SEGURANCA); aqui só cito.

## Achados
- A1 (recomendado) .github/workflows/diario.yml:41 · o diario.yml tem o mesmo passo do uutils com o update sem a restrição às fontes do Ubuntu; o mesmo 403 de terceiros derruba o diário. Cartão depois do merge, fora do escopo deste PR (o brief cobre só o ci.yml).

## Parecer
Aprovado no head bd53cb5d: a mudança faz o que a ideia pede, nos dois jobs, com teste de comportamento e prova viva no CI do head; nada a devolver. A1 é recomendado e vira cartão nas ideias.
