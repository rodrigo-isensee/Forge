---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-volta-selada
commit: 4ce6a7870abfac9df050563574b532ee4c9aad3b
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: volta-selada (BRIEF-VOLTA-CONTA-SEM-SELO, E14.374 e E14.385), revalidação das voltas 1 e 2

- ci: 4ce6a7870abfac9df050563574b532ee4c9aad3b verde

Delta lido com `forge-check parecer delta docs/qa/v048-volta-selada.md` (intervalo 7b748f75..4ce6a787, sem o que veio da develop): bin/forge-check, bin/forge-testes, changelog.d/v048-volta-selada.md, tests/mutantes/v048-volta-selada.json, tests/test_brief_volta_selada.py.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 segurança: a contagem vale pelo nome selado, sem exigir o sha; o sha só do anterior | test_selo_com_outro_sha_nao_vale (2a metade invertida), test_volta_selada_editada_segue_contando | selado editado 1 byte; selo com outro sha | prova (asserção) na base; passa no head; M4 realinhado morre |
| A2 segurança: conferir_volta recusa anterior nunca selado | test_conferencia_recusa_anterior_nunca_selado | Volta-de: para brief sem linha de selo | prova (asserção) na base; passa no head; M7 morre |
| A1 review e QA: módulo no mapa FORGE_CHECK | test_testes_tocados.MapaDoForgeCheck | módulo novo | verde (3 testes OK) |
| Regressão: rascunho fora da contagem, R-QA segue contando | os 6 testes herdados do módulo | rascunho vizinho | passam no head e na base (guardas, já cobertas por M1, M2, M5, M6) |

## Cenários e resultado real
- Vermelho: `bin/forge-testes --vermelho 7b748f75 --modulos tests.test_brief_volta_selada` abriu com `vermelho: base=7b748f753cf3 head=4ce6a7870abf`; `contagem: não prova (passa na base)=6; prova (asserção)=3`. Os 3 provam: test_conferencia_recusa_anterior_nunca_selado, test_selo_com_outro_sha_nao_vale, test_volta_selada_editada_segue_contando.
- Mutação: `bin/forge-mutante tests/mutantes/v048-volta-selada.json --base 7b748f75` com `base=7b748f753cf3 ... rev=4ce6a7870abf`; M1, M2, M4 (realinhado), M5, M6, M7 morreram; nenhum sobrevivente.
- Cobertura: `--cobertura --base 7b748f75` lista as linhas de guarda mudadas em bin/forge-check como cobertas (M7 em 5109); a única `apagada` é a guarda removida de propósito em voltas_da_branch (A1 da segurança), coberta pelo M4 novo.
- MapaDoForgeCheck verde.
- CI do head 4ce6a787 (PR #1013): `gh pr checks` com suíte partes 1 a 5, teto de pulados, instalação, verificações longas, pareceres, passos, python 3.14 e catraca (conferência) em pass; os `skipping` são jobs de push na develop.
