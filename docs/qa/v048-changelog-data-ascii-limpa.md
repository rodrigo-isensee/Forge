---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-changelog-data-ascii-limpa
commit: f03ddcebcbd053ac97e15f0aff4c153a0648d49e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 CHANGELOG-DATA-ASCII (E14.141)

- ci: f03ddcebcbd053ac97e15f0aff4c153a0648d49e verde

Diff conferido contra a base c6edfe252eb2: `bin/forge-changelog:208` troca `\d` por `[0-9]` na data do release; teste novo, spec de mutante e fragmento de changelog. Sem especificação de UX nem contrato de API: a obrigação é a recusa de data com dígito não ASCII (`R-QA`, regra de correção).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Data com dígito Unicode (árabe-índico, largura total) é recusada, sem gravar | `tests.test_changelog.Release.test_data_com_digito_nao_ascii_e_recusada_sem_mexer` | dígito fora de [0-9], no fim e no início do campo; CHANGELOG, manifesto e fragmento intactos | passou (head); falha na base |
| Data ASCII válida segue aceita | testes `Release` existentes | formato AAAA-MM-DD válido | passou |

## Cenários e resultado real
- Vermelho: `bin/forge-testes --vermelho c6edfe252eb2 --modulos tests.test_changelog` → `vermelho: base=c6edfe252eb2 head=f03ddcebcbd0`; `test_data_com_digito_nao_ascii_e_recusada_sem_mexer · H=ok · B=falha · prova (asserção)`; contagem: prova (asserção)=1, passa na base=100.
- Mutação: `bin/forge-mutante tests/mutantes/v048-changelog-data-ascii.json` → `M1 · morreu · bin/forge-changelog:208`. Um mutante para a única linha de guarda mudada; cobertura da lista conferida contra o diff.
- CI do head: run `CI` do f03ddceb concluído com sucesso (suíte completa); não rerodei a suíte.
