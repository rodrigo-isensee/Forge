---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-gerador-diagnostico-excecao
commit: 4d72669b5e49d374e5b16b9f984c75a1beea491b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: gerador-diagnostico-excecao (E14.80)

- ci: 4d72669b5e49d374e5b16b9f984c75a1beea491b verde

## Critério → teste → resultado
Obrigação (E14.76): gerador que quebra com exceção sai como gerador vermelho, não desatualizado, rc 1 mantido.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| exceção = vermelho numa linha, nos dois modos, rc 1 | test_excecao_do_gerador_e_gerador_vermelho_numa_linha_nao_desatualizado | `--conferir` rc 1 (antes lido como desatualizado); sem "Traceback" na saída | passou |
| traceback só citado com rc 0 não é exceção | test_traceback_citado_com_rc_0_nao_e_excecao | rc 0 com texto "Traceback" | passou |

## Cenários e resultado real
- Módulo `tests.test_gerar_derivados`: 12 testes, OK; `scripts/gerar-derivados.py --conferir` real: rc 0, tudo em dia.
- vermelho: base=8c29c29930bd head=4d72669b5e49 módulos=test_gerar_derivados; revertidos à base: changelog.d/v048-gerador-diagnostico-excecao.md, scripts/gerar-derivados.py. O teste da exceção cai na base (`prova (asserção)`). O teste do traceback com rc 0 passa na base (`não prova (passa na base)`): é guarda de falso positivo, que o mutante M2 prova (morre). O brief dizia 2 vermelhos na base; é 1 mais 1 guarda do mutante.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-gerador-diagnostico-excecao.json`), um por linha de guarda mudada (49 e 66): M1 morreu · gerar-derivados.py:49; M2 morreu · gerar-derivados.py:49; M3 morreu · gerar-derivados.py:66. Saída 0, sem sobrevivente.
- Borda lida no código: a exceção é a última linha do traceback, cortada em 300 caracteres; gerador que sai rc diferente de 0 sem traceback segue pelos ramos antigos (desatualizado ou vermelho rc=N), cobertos pelos testes existentes.
