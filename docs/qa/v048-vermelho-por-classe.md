---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-vermelho-por-classe
commit: df7800f0b4d4bf69638cf61e9fbe76d0dfa3f0fd
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 forge-testes --vermelho aceita a classe (E14.750 / E14.775, PR 1061)

- ci: df7800f0b4d4bf69638cf61e9fbe76d0dfa3f0fd verde (gh pr checks 1061: tudo pass, fora `bateria (espera parecer)` pendente, que é o agregador do parecer)
- Clone próprio de revisão (`~/.forge-contrib/wt/qa-1061-e14775`), detached no head; sem uso da cópia do autor.

## Critério → teste → resultado
Sem UX: critérios do brief (`.Classe` em `--modulos`; módulo em subpasta; vermelho na base por classe; catraca não afrouxada).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `test_x.Classe` e `tests.test_x.Classe` rodam só a classe e dão o veredito dela | test_vermelho_por_classe_roda_so_a_classe_pedida_e_da_o_veredito_dela | classe nova no diff; classe inexistente (rc≠0); módulo sem arquivo (rc 2) | passou |
| módulo de subpasta com classe (`evals.test_novo.T`) | test_vermelho_por_classe_aceita_modulo_de_pacote | pacote | passou |
| prova por classe na base: herdada continua "não prova" | test_vermelho_por_classe_marca_herdada_o_teste_que_a_base_ja_tinha | teste herdado | passou |
| teste que cai na base e no HEAD em módulo mudado é falha da entrega | test_vermelho_por_classe_trata_a_classe_do_modulo_do_diff_como_mudada | dívida × entrega | passou |
| catraca não afrouxada | checks `catraca` e `catraca (conferência)` do CI no head; o diff não toca `tests/catraca.py` nem `tests/config.json` | n/a | passou |

## Cenários e resultado real
- Vermelho (rodado por mim): `bin/forge-testes --vermelho c7616aeafb942c89a472f0a86cd8c2d876bc3e04 --modulos test_testes_tocados.Vermelho --prazo 600`, rc=0. `vermelho: base=c7616aeafb94 head=df7800f0b4d4 módulos=test_testes_tocados.Vermelho (restrito por --modulos)`; os 4 testes novos `test_vermelho_por_classe_*`: `H=ok · B=falha · prova (asserção)`.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-vermelho-por-classe.json`: M1 a M5 morreram (linhas 149, 1018, 1071, 1064, 1067). Specs editadas rodadas à parte: `v0478-selecao-testes.json` M1-M6 morreram (M6 = linha 1048, a chave de ordenação); `vermelho-tests-evals.json` M1-M11 morreram.
- `--cobertura --base c7616aeafb94`: toda condição mudada tem mutante (1018, 1048, 1067, 1071 cobertas; "declarado, não provado" é o aviso padrão, provado acima).
- Módulo `tests.test_testes_tocados.Vermelho` local: 40 testes, OK.
- Bordas lidas no diff: `.Classe` exige maiúscula inicial; `test_x.Classe.test_metodo` não é aceito (erro de uso), coerente com o escopo "classe".

## Achados
- A1 (recomendado) bin/forge-testes:1015 · `--modulos test_x.Classe` com classe que o HEAD não tem só falha por "sem teste"; a mensagem não diz que a classe não existe. Cosmético, vira cartão.
