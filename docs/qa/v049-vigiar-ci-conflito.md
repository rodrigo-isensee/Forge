---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vigiar-ci-conflito
commit: 737f607d15cd4daa3f46caa9548f43fc6d950411
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 vigiar-ci-conflito (E1.1398, PR 1387)

- ci: 737f607d15cd4daa3f46caa9548f43fc6d950411 verde

Escopo: só os testes do item (E1.1378, corte 2 de ABRIR-PR-E-ENVIO-COM-CONFLITO-SEM-CI: `forge-vigiar-ci` lê `mergeable`). Sem suíte nem mutação, como manda o brief; `tests/mutantes/v049-vigiar-ci-conflito.json` fica com a mutação oficial do Controlador (`mutante-1387.log`). O head do PR já avançou para 6b5e747f (só o parecer de review em docs/reviews/); o código é o de 737f607d.

## Achados
- A1 (recomendado) tests/test_vigiar_ci.py:454 · `test_v3` (UNKNOWN com rollup vazio espera) e `test_v4` (MERGED com conflito sobrando) passam também na base; são guardas de não regressão, não provam a correção. Aceitável; v1, v2, v5 e v5-teto provam.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| PR CONFLICTING com rollup vazio sai `fim=conflito` (1) na 1.ª leitura | Conflito.test_v1 | rollup vazio; 1 leitura só | passou; vermelho na base (asserção) |
| Verde antigo não vale com CONFLICTING | Conflito.test_v2 | rollup todo verde | passou; vermelho na base |
| UNKNOWN não dá verde: relê e depois verde | Conflito.test_v3 | UNKNOWN com rollup vazio | passou; não prova na base (A1) |
| MERGED vence o conflito sobrando | Conflito.test_v4 | estado fora de OPEN | passou; não prova na base (A1) |
| UNKNOWN com CI verde relê e vê o conflito | Conflito.test_v5_unknown | 2 leituras | passou; vermelho na base |
| mergeable UNKNOWN ou ausente por 10 leituras: `fim=erro` (2) | Conflito.test_v5_mergeable_que_nao_chega | teto 10; campo ausente (None) | passou; vermelho na base |
| Leitura do gh pede `mergeable`; doc em `skills/esperar-estado/envio-longo.md` coerente com o código | LEITURA_DO_PR (gh falso) nos 42 testes | n/a | passou |

## Evidência
- Local: `python3 -m unittest tests.test_vigiar_ci` → Ran 42 tests, OK (36 s).
- Vermelho (`forge-testes --vermelho origin/develop --modulos test_vigiar_ci.Conflito`), saída 0: `vermelho: base=261ce0da1f64 head=6b5e747f38a4`; revertidos à base: bin/forge-vigiar-ci, changelog.d/v049-vigiar-ci-conflito.md, docs/reviews/v049-vigiar-ci-conflito.md, skills/esperar-estado/envio-longo.md; contagem: não prova (passa na base)=2; prova (asserção)=4.
- CI do 737f607d (check-runs): suíte 1 a 10/10, instalação, python 3.14, teto de pulados, catraca (conferência), bateria (passos, pareceres, verificações longas, suíte verde falta parecer), árvore já provada: success; `bateria` e `catraca` esperam o parecer.
- Leitura do código: `mergeable` CONFLICTING sai antes do rollup; verde só com MERGEABLE; o contador de leituras incertas só conta com o CI verde. Sem defeito.
