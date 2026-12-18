---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c2
commit: b855d9deab0fa9326f1d06d80171e2e6c3b40283
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2720, PR 1585, 2º corte da mescla automática, RB3)

1ª rodada (R-REVIEW): diff `ce8233b2..b855d9de` lido inteiro: `bin/forge-fechar` (+27), `tests/test_fechar.py`, `tests/test_fechar_automatico.py`, `tests/mutantes/v049-mescla-automatica-c2.json` e `changelog.d/v049-mescla-automatica-c2.md`. Conferi contra o RB3 e os casos CA5 e CA6 de `docs/security/ataques-mescla-automatica-develop.md` (branch `melhoria/v049-mescla-automatica-develop`, E1.2575).

afrouxamento real: não. Sem `--disparo` nada muda (`test_sem_o_disparo_nada_e_relido`). Com ele, o corte só acrescenta paradas antes do merge. A falta do A1 vem de antes, do 1º corte com o passo 6: este diff não a cria, mas também não a fecha.

## Achados
- A1 (bloqueante) bin/forge-fechar:2851 · RB3 pede "não é rascunho" no instante do merge. Com --disparo, se o PR volta a rascunho depois do 3c, o passo 6 roda gh pr ready e mescla (sonda S1). reler_no_merge lê isDraft e o descarta (:2619), e roda depois do ready (:2865). Pare antes do ready, com teste e mutante.
- A2 (recomendado) bin/forge-fechar:2620 · as guardas "não reli o título" (:2620) e "não reli o corpo" (:2623) não têm teste do ramo de falha nem mutante na spec. Só a dos rótulos tem (R-QA, mutantes declarados: um por linha de guarda).
- A3 (recomendado) bin/forge-fechar:2629 · o RB3 pede o status mais novo em success, da conta do dono, em parecer-review, parecer-qa e parecer-seguranca. O código só compara com o snapshot do 3c. Hoje o check exigido bateria barra parecer ausente; vale checar success por contexto quando o disparo existir.

## Sondas
- S1 · teste com pre_apos_checks em "develop true" (PR volta a rascunho na espera do passo 4) e --disparo, no clone do head b855d9de · espera: rc=1, para no passo 6, sem merge · obtido: rc=0, "o rascunho #7 vira pronto" e gh pr merge --match-head-commit

## Parecer
Reprovado pelo A1.

O que o RB3 pede e o que o diff entrega:
- **Rodada do head em queued ou in_progress (CA6):** coberta (`bin/forge-fechar:2615-2618`). A leitura é `check-runs?filter=latest`, mais larga que só `ci.yml` e `catraca.yml`, o que é aceitável (mais estrito). O `unlabeled` enfileirado depois da catraca verde para: `test_rodada_em_fila_no_instante_do_merge_para`.
- **Título com afrouxa-regra:** coberto. A busca é `ascii_downcase | contains`, mais larga que `[afrouxa-regra`.
- **Rótulo aplicado, ou pedido em item marcado do corpo e depois tirado (CA6):** coberto (`:2622-2627`). A menção solta e a caixa desmarcada seguem, e há teste de controle para isso.
- **Status mais novo de cada parecer-* (CA5):** coberto como "mudou desde o 3c". O `parecer-qa` em failure, mais novo que o success lido no 3c, para: `test_parecer_que_virou_failure_depois_da_elegibilidade_para`. O status velho atrás do novo não conta, e o mutante `first`→`last` morreu. Ressalva no A3.
- **Leitura que falha:** fecha nas rodadas, nos rótulos e nos pareceres. O título e o corpo também morrem pelo `die`, mas sem teste (A2).
- **Estado OPEN, base, head e fork:** seguem no `ler_pr_antes_do_merge` (`:2842`, `:2848` e `:2862`).
- **Rascunho:** não fecha (A1). O 3c recusa o rascunho (RB8). Depois disso, o passo 6 trata `pre_rascunho=true` como o rascunho de sempre do fluxo manual e o marca como pronto. Assim, o dono que volta o PR a rascunho durante a espera do CI para segurar o disparo vê o PR mesclado mesmo assim. A correção é pequena, cerca de 1 linha (`[ "$automatico" = 1 ] && [ "$pre_rascunho" = true ] && die ...` antes do bloco do ready), mais o teste com `pre_apos_checks` e o mutante. O corpo do PR diz que o passo 6 "relê rascunho"; ele relê, mas para torná-lo pronto.

Legibilidade: `reler_no_merge` lê `isDraft`, `isCrossRepository` e `author` só para descartá-los (`read -r _ _ _ _ cita _`). Com o A1 corrigido, o `isDraft` dessa leitura pode ser usado ou a consulta pode pedir só `title`. Não é achado separado.

Tamanho (H1): 26 linhas de comportamento em `bin/forge-fechar`, dentro do teto, e um comportamento só.

Ferramentas (citadas, sem refazer): o job `mutação (specs do diff)` do CI passou com a spec do diff, com os 14 mutantes declarados. O shellcheck roda na bateria verde. À mão rodei só `tests/test_fechar_automatico.py` no clone do head: 31 testes, OK.

- ci: b855d9deab0fa9326f1d06d80171e2e6c3b40283 verde
gh pr checks 1585: todos os checks concluídos e verdes, `instalação (python 3.14)` inclusa; só `bateria (espera parecer)` está pendente, à espera do parecer.
