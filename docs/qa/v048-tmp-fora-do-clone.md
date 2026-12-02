---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-tmp-fora-do-clone
commit: d93915ff49eb2dcbf5bae89dfdfb9881ae9ac6fe
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 · pastas temporárias dos testes do forge-check fora do clone (E14.1091)

- ci: d93915ff49eb2dcbf5bae89dfdfb9881ae9ac6fe verde

`gh pr checks 1104` no head: todos os checks concluídos e verdes (suítes 1/10 a 10/10, python 3.14, instalação, pareceres, passos, teto de pulados, catraca (conferência)); só `bateria (espera parecer)` aguarda o parecer, como previsto.

## Critério → teste → resultado
O pedido é uma correção de teste sem especificação de UX; as obrigações vêm do corpo do PR (cartão FORGE-CHECK-TMP-FORA-DO-CLONE).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cópia, `-proc` e `-casa` nascem fora do clone | `test_pastas_do_teste_fora_do_clone_e_apagadas_no_fim` | pasta dentro de `RAIZ.parents` | passou |
| `-proc` do `kanban` é apagado (antes vazava) | mesmo teste (`doCleanups` e depois nenhuma pasta existe) | vazamento de pasta | passou |
| Temporária na raiz ou em subpasta do clone é recusada | `test_pasta_temporaria_dentro_do_clone_e_recusada` | `RAIZ` e `RAIZ/tests`; pasta fora aceita | passou |

## Cenários e resultado real
- Diff contra a develop: só `tests/test_forge.py` (+31/-1) e o fragmento `changelog.d/`. Nenhum código de produção; `bin/forge-check` intocado.
- `python3 -m unittest tests.test_forge.ForgeCheck` na cópia do QA: `Ran 60 tests ... OK`.
- Sem sobra: nenhuma `forge-check-*` solta em `/tmp` depois da rodada.
- Mutantes à mão (o `forge-mutante` não muta arquivo de teste; script próprio, restaura o arquivo no fim, árvore limpa depois):
  - M1 `if base == RAIZ:` (sem `RAIZ in base.parents`): `FAILED (failures=1)` em `test_pasta_temporaria_dentro_do_clone_e_recusada` (morreu).
  - M2 sem o `addCleanup` do `-proc`: `FAILED (failures=1)` em `test_pastas_do_teste_fora_do_clone_e_apagadas_no_fim` (morreu).
- Vermelho antes do verde: os dois testes novos chamam `pasta_fora_do_clone`, que não existe na base, então nela não passam; a prova por mutação acima mostra que cada um falha sem a sua guarda. `forge-testes --vermelho origin/develop --modulos test_forge` (módulo inteiro) não terminou no prazo desta sessão: sem veredito, não conta como vermelho.
- Saída do vermelho: `vermelho: base=37048f5afe61 head=d93915ff49eb módulos=test_forge (restrito por --modulos)` e `test_forge · sem veredito (prazo, sinal ou executor sem registro em B)` (B estourou 600 s).
- Observação: o `-casa` já tinha `addCleanup` na base.
