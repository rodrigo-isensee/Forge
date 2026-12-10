---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vigiar-ci-conflito
commit: 737f607d15cd4daa3f46caa9548f43fc6d950411
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049-vigiar-ci-conflito (E1.1399, PR 1387, corte 2)

Diff `261ce0da..737f607d`: `bin/forge-vigiar-ci` (campo `mergeable` na leitura, `fim=conflito`, teto do verde sem MERGEABLE), a classe `Conflito` em `tests/test_vigiar_ci.py`, a spec de mutantes, o texto de `skills/esperar-estado/envio-longo.md` e o fragmento do changelog. Sem workflow, dependência nem segredo; só leitura do gh (R-CUSTO intacto).

## Gatilhos
Gatilhos: controle do Forge cuja saída `fim=verde` serve de prova de CI verde (ataques V1 a V8 do estudo E1.1371, corte 2).

## Ataques (estudo E1.1371, corte 2)
- **V1 e V2 (conflito gira sem fim ou sai verde com rollup antigo):** fechados. `bin/forge-vigiar-ci:167-168` devolve `fim=conflito` 1 antes de ler o rollup. Testes `test_v1_conflito_com_rollup_vazio_sai_na_primeira_leitura` e `test_v2_conflito_com_verde_antigo_nao_e_verde`.
- **V3 (UNKNOWN com verde antigo vira verde):** fechado. `fim=verde` só sai de `veredito` como `VERDE` (`:189`, o único retorno com código 0 em OPEN) e `main` o troca por releitura quando `mergeable != "MERGEABLE"` (`:218-221`); no teto de 10 leituras, `fim=erro` 2. Lista positiva: só a cadeia exata `MERGEABLE` passa. Testes `test_v5_unknown_com_verde_antigo_rele_e_ve_o_conflito` e `test_v5_mergeable_que_nao_chega_sai_erro_no_teto` (UNKNOWN e campo ausente).
- **V4 (MERGED lido como conflito):** fechado pela ordem, `state` antes do `mergeable` (`:163-168`); teste `test_v4_merged_com_conflito_sobrando_e_merged`.
- **V5b (gh falha ou sem o campo):** falha fechada; rc diferente de 0 dá `fim=erro` 2 (`:205-208`), campo ausente cai no teto.
- **Linha `fim=` forjada pelo valor do campo:** o `mergeable` entra na mensagem por `escapar` (`:221`); a quebra de linha sai `\u000a`.
- **V7 (lista de saídas fora da docstring):** `skills/esperar-estado/envio-longo.md:33-41` ganhou `fim=conflito` e o teto.
- Sem caminho de ataque, sem achado: o contador `incertos` (`:203`, `:219`) não zera quando o CI volta a pendente, então o teto pode chegar antes de 10 leituras seguidas; o efeito é `fim=erro` mais cedo, falha fechada. O teste do `mergeable` está em `main` e não em `veredito`; nenhum outro módulo chama o `veredito` deste arquivo (grep em `bin/` e `tests/`).

Sonda local (nenhuma prova bloqueante): `main` com `ler_pr` falso, rollup verde completo e `mergeable` ausente, `UNKNOWN`, `mergeable`, `MERGEABLE ` (com espaço), lista `["MERGEABLE"]`, `True`, vazio, `None` e `X` + quebra + `fim=verde`: todos rc 2 em 10 leituras, nenhum `fim=verde`; `MERGEABLE`: rc 0 na 1.ª; `CONFLICTING`: rc 1 na 1.ª. Rodei `tests.test_vigiar_ci -k Conflito` no 737f607d: 6 testes OK.

Fora do corte (já nos cartões do estudo E1.1371): H5 (`strict=false`, o verde antigo com MERGEABLE vale), V6 (`fim=sem-ci`), V8 (alvo por nome de branch).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 737f607d todo verde (suíte 1-10, bateria, catraca, instalação, teto de pulados, árvore já provada); a mutação oficial roda o Controlador.
- ci: 737f607d15cd4daa3f46caa9548f43fc6d950411 verde

Ferramentas: leitura estática do diff, unittest local da classe nova e sonda local da função `main`. Sem varredura de segredo nem de dependência: o diff não traz segredo, dependência nem workflow.
