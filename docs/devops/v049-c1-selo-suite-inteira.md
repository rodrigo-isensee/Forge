---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-c1-selo-suite-inteira
commit: 5d75e5b711c33c16f00a104b88debc7303d241de
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-18
---
# Review de devops: v049-c1-selo-suite-inteira

## Achados
- A1 (recomendado) .github/workflows/ci.yml:1 · `actionlint` e `zizmor` ausentes nesta estação; o workflow não foi validado por eles (ferramenta ausente é achado; `scripts/preparar-estacao.sh` as instala).

## Detalhes
Aprovado. PR 1583, head 5d75e5b7, diff inteiro contra a develop. Afrouxamento real: não. Aperta o controle.

- ci: 5d75e5b711c33c16f00a104b88debc7303d241de verde

`.github/workflows/ci.yml` (job `arvore`): novo passo `modo` (constante `inteira`; `case` rejeita valor fora de `inteira|afetados`; saída `modo` do job). O passo-selo passa a se chamar `suíte inteira, árvore testada <árvore>` e ganha `steps.modo.outputs.modo == 'inteira'` no `if`. Sem entrada não confiável em `run:`, sem permissão, ação, cache ou artefato novos; um passo a mais dentro de job existente (teto de jobs intacto).

`scripts/arvore-testada.py`: `bateria_do_run_do_pr` exige o selo sempre (antes só com a árvore do head diferente da do commit), por igualdade exata do nome. `ancestral` é falso só com a árvore selada diferente, e a conferência da base segue no resto (comportamento anterior preservado). Falha fechada: run antigo com o nome velho do selo não prova; o push na develop roda as 10 partes (custo único de transição, sem risco). Em `prova_do_pr` o `continue` guarda a ancestralidade como antes.

Catraca: a guarda `if selo:` apagada é lida como afrouxamento, mas o ramo sem selo agora reprova mais; é falso positivo coberto pelos mutantes C1-M3 e C1-M4 e pelo rótulo `afrouxa-regra` já posto no PR. O `catraca` e o `catraca (conferência)` vermelhos esperam isso (checks fora desta conferência pelo brief).

CI: `gh pr checks 1583` no head, run 50209471987 (success): bateria (passos, verificações longas, python 3.14, suíte verde), as 10 partes da suíte 3.12, teto de pulados, instalação 3.14, mutação (lista e as três specs do diff) e `árvore já provada na develop` verdes. Pendentes ou vermelhos só `bateria (espera parecer)`, `catraca` e `catraca (conferência)`, os que esperam o parecer ou o rótulo. Não rodei a suíte.

Ferramentas: `shellcheck` presente; o passo novo é um `case` simples. `actionlint` e `zizmor` ausentes (A1). Sintaxe Python de `arvore-testada.py` lida no diff; o CI cobre o resto.

## Custo e rollback
Custo zero (`R-CUSTO`): um passo de segundos, sem serviço, cache ou artefato. Uma rodada completa de 10 partes na develop no primeiro push após o merge, por causa do nome novo do selo. Rollback: reverter o commit do PR (critério já escrito no corpo: push de PR legítimo rodando as 10 partes sempre), sem migração.
