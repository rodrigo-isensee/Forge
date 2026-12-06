---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-ancestral-pareceres
commit: f32fa400dc837d0f48d8f55cd547c042a9aa0bc7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1262, ENTREGA-REVALIDACAO-HEAD-DE-PARECER, volta 1, E1.595)

Gatilhos: controle do Forge (conferência da entrega em `bin/forge-check`), parecer de portão como prova.

Volta 1. A rodada anterior (E1.581, `commit: 87409a67`, reprovada com o A1) fica no git, em `bd5608e7`. Delta lido: `forge-check parecer delta` (intervalo `87409a67..df6db3ab`). No domínio só entra `bin/forge-check:4195` e `4212-4215`. Os testes e os mutantes ficam fora do domínio e foram lidos só para provar o A1. Os commits depois do código (`d6581f9f`, `df6db3ab`) só trazem os pareceres de review e de QA.

- ci: f32fa400dc837d0f48d8f55cd547c042a9aa0bc7 verde

## Estado dos achados anteriores
- A1 (bloqueante): corrigido. O isento novo agora tem a mesma guarda do E50.6 (A4) que existe em `parecer_mesclado_na_volta` (`bin/forge-check:3976`). Em `bin/forge-check:4212-4215`, `sobre_o_codigo` cai quando `autores()` está vazio (falha fechada) ou contém `PAPEL_DO_BRIEF_DO_PARECER[tipo]`, a menos que o parecer seja o trazido (`parecer_trazido`, blob do último `parecer conferido` do Histórico). `autores` (linha 4195) é o mesmo `autores_da_volta` do E50.6, em cache e calculado só quando é preciso. `tipo` vem sempre de `PASTA_E_REGRA` (o `ancorado` o exige), e as quatro chaves dele estão em `PAPEL_DO_BRIEF_DO_PARECER`, então não há `KeyError`. Teste: `test_parecer_do_papel_autor_da_volta_segue_fora`. Mutantes em `tests/mutantes/v049-entrega-ancestral-pareceres-2.json`: um tira a guarda (`bin/forge-check:4213`) e outro tira o `or sobre_o_codigo` (`bin/forge-check:4215`). O mutante do `ancorado` em `tests/mutantes/v049-entrega-ancestral-pareceres.json` foi realinhado à linha 4212. A mutação roda no CI.

Sondas rodadas de novo, sobre as fixtures de `tests/test_entrega_ancestral_pareceres.py`, com o forge-check do head e com o da volta 0 (`git archive bd5608e7`):
- S1 (brief de codigo de forge:tech-lead e parecer de review sobre X): head `fora (parecer não conferido ou superado)`, rc 1. Volta 0: `ok (anexo do portão)`, rc 0.
- S1b (a mesma sonda com forge:security-engineer autor e o parecer em `docs/security/`): head fora, rc 1. Volta 0: ok, rc 0.
- S2 (autor de outro papel, um agente de desenvolvimento): `ok (anexo do portão)`, rc 0, no head e na volta 0. É o caso aceito pelo critério do E50.1: o hook `conformidade` barra a pasta do portão para esse papel.

O módulo afetado (`tests.test_entrega_ancestral_pareceres`, 15 testes) passa no head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Nenhum mutante foi rodado localmente; a suíte inteira e a mutação valem pelo CI do `f32fa400` (suíte 1-10, bateria, catraca da conferência e instalação, lidos nas check-runs do sha).
