---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-regra-na-hora-da-decisao
commit: 71c1f9965e91ae110f7b2862024afe1c858e6b22
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 regra na hora da decisão (E14.1004, PR 1093)

- ci: 71c1f9965e91ae110f7b2862024afe1c858e6b22 verde

Escopo: só o diff contra a develop (R-DECISAO.md, `tests/config.json`, teste novo, spec de mutantes, fragmento de changelog). Regras com ID: `R-DECISAO`, `R-QA`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Regra "a que muda regra vira PR na hora" em R-DECISAO | `test_decisao_que_muda_regra_vira_pr_na_hora_em_que_e_gravada` | frase exata na linha "Decisão só vale gravada" | passou |
| Invariante da frase em `tests/config.json` | CI (suíte inteira) | n/a | passou |
| Nenhuma regra sumiu na compactação | diff do R-DECISAO | 22 itens (bullets e títulos) antes e depois | passou |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_regra_na_hora_da_decisao`): `vermelho: base=139e8663e17e head=71c1f9965e91`; H=ok, B=falha, "prova (asserção)"; contagem prova=1.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-regra-na-hora-da-decisao.json`): M1 morreu, M2 morreu (R-DECISAO.md:24). Um mutante por linha de guarda mudada (a única linha de regra nova é a de "Decisão só vale gravada").
- Compactação: 7 linhas trocadas por 7; as trocas são de redação ("usuário" para "dono", "retrospectiva" para "retro", fora a menção a `KANBAN.md` no painel); os 22 itens da regra continuam, e os invariantes anteriores ficam intactos.
- Suíte inteira: CI do PR no mesmo sha, todos os checks verdes fora `bateria`, que espera parecer.
