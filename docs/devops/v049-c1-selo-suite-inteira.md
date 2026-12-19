---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-c1-selo-suite-inteira
commit: 1aa9ec6d8eb13dd8854fe86b9b1e017f4af7ce2b
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-19
---
# Review de devops: v049-c1-selo-suite-inteira

## Achados
- A1 (recomendado) .github/workflows/ci.yml:1 · `actionlint` e `zizmor` ausentes nesta estação; o workflow não foi validado por eles (ferramenta ausente é achado; `scripts/preparar-estacao.sh` as instala).

## Detalhes
Aprovado. Revalidação do PR 1583 no head 1aa9ec6d, delta desde 5d75e5b7 (`forge-check parecer delta`). Afrouxamento real: não. Aperta o controle.

- ci: 1aa9ec6d8eb13dd8854fe86b9b1e017f4af7ce2b verde

Delta no domínio: só `scripts/arvore-testada.py` (E1.2919). Em `bateria_do_run_do_pr`, duas guardas fechadas (`type(selo) is not str` e `not SHA.fullmatch(selo)`) vêm antes de qualquer uso do selo. Mudança de comportamento: selo `None`, vazio ou fora de 40 hex agora reprova com motivo (antes, o selo vazio casaria o passo de nome só com o prefixo e `None` lançaria). O único chamador (linha 175) passa a árvore do head, que tem o formato; o caminho legítimo segue provando (controle do teste). Falha fechada, sem custo, permissão, ação, cache ou artefato novos. O `.github/` não mudou no delta.

Fora do domínio, só lido: o teste `test_c1_4_selo_sem_arvore_no_formato_nao_prova` cobre `None`, vazio e 39 dígitos, com o controle positivo; os mutantes das duas guardas estão em `tests/mutantes/v049-c1-selo-suite-inteira.json` (job de mutação verde).

CI: `gh pr checks 1583` no head: bateria (passos, pareceres, verificações longas, python 3.14, suíte verde), as 10 partes da suíte 3.12, teto de pulados, instalação 3.14, mutação (lista e as três specs do diff) e `árvore já provada na develop` verdes. Pendentes ou vermelhos só `bateria (espera parecer)` (espera este parecer), `catraca` e `catraca (conferência)` (rótulo do dono, `R-CONFORMIDADE`, não é achado por brief).

Prova local: `python3 -m unittest tests.test_arvore_testada` rc=0, 39 testes OK. `shellcheck` presente; `actionlint` e `zizmor` ausentes (A1).
