---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-decisao-dono-acima-regra-projeto
commit: 209238429f5e3129681d1bd0dc687ef06ed5c75a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: decisão do dono acima da regra do projeto (PR 1084, E14.926)

- ci: 209238429f5e3129681d1bd0dc687ef06ed5c75a verde

Diff contra a develop (6 arquivos): `R-DECISAO` ganha a linha "Dono acima do projeto" (e o texto é enxugado), a "decisão óbvia" vai para `skills/falar-com-o-dono/pergunta-pendente.md`, invariantes em `tests/config.json`, teste novo e spec de 3 mutantes.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Decisão do dono vence a regra do projeto (`praticas.md`, ADR), gravada como exceção com data | `test_a_decisao_do_dono_vence_a_regra_do_projeto_como_excecao_com_data` | limite "só regra do projeto"; exige data | passou |
| Nunca vale mais que regra com ID, `R-SEGURANCA` ou `R-MAIN` | `test_nunca_acima_das_regras_com_id_da_seguranca_nem_da_main` | limite superior da exceção | passou |
| Texto movido (decisão óbvia) segue no repositório | invariantes de `tests/config.json` e bateria do CI | n/a | passou no CI |

## Vermelho antes do verde
`bin/forge-testes --vermelho origin/develop --modulos test_decisao_dono_acima_projeto`:
```
vermelho: base=31fd608c8e61 head=209238429f5e módulos=test_decisao_dono_acima_projeto (restrito por --modulos)
revertidos à base: changelog.d/v048-decisao-dono-acima-regra-projeto.md, docs/regras/R-DECISAO.md, skills/falar-com-o-dono/pergunta-pendente.md
...test_a_decisao_do_dono_vence_a_regra_do_projeto_como_excecao_com_data · H=ok · B=falha · prova (asserção)
...test_nunca_acima_das_regras_com_id_da_seguranca_nem_da_main · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=2
```

## Mutantes (`bin/forge-mutante tests/mutantes/v048-decisao-dono-acima.json`)
```
forge-mutante: pedido=v048 rev=209238429f5e spec=4a6659dee8ea6a84ab51a0e868c7406c957c6bcb4062777b4310b7ab216e7e68
M1 · morreu · docs/regras/R-DECISAO.md:14
M2 · morreu · docs/regras/R-DECISAO.md:14
M3 · morreu · docs/regras/R-DECISAO.md:14
```
A linha de guarda mudada no diff (a nova regra) tem um mutante por cláusula (escopo, data, limite); nenhum sobrevivente.
