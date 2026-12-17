---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-metrica-inicio-develop
commit: ad78116cd13ceedf9e5d03f29d9149977e0526ff
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049-metrica-inicio-develop (E1.2608), PR 1564, revalidação da volta 2

Escopo: só o delta `a6527606..ad78116c` (`bin/forge-contador` RAMO_FORA sem o `$`, `tests/test_forge_contador.py`, spec de mutantes `-3` com o mutante novo). Cópia própria `/root/.forge-contrib/wt/v049-metrica-inicio-develop-qa-engineer-2` no head `ad78116c`. Offline, só git local (`R-CUSTO`).

- ci: ad78116cd13ceedf9e5d03f29d9149977e0526ff verde
`gh pr checks 1564` no head (run 49948162656, headSha `ad78116c`): suíte 1 a 10 de 10 (3.12), instalação 3.14, mutação das 4 specs do diff, teto de pulados, bateria (pareceres, passos, verificações longas), catraca: todos `pass`; `skipping` só os de push na develop. Pendente só `bateria (espera parecer)`, que espera este parecer.

## Critério → teste → resultado
| Obrigação do delta | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| RAMO_FORA reconhece release com sufixo depois da versão | `test_release_com_sufixo_depois_da_versao_nao_e_item` | `release-0.49.4-com-1341` fora; `release-0-48-3` fora; `melhoria/a` é item | passou; vermelho na base (asserção) |
| Sonda S2 (PR 1344) | `bin/forge-contador --inicio --ref 0e6c434b` | release com sufixo | 17 itens, `#1344` fora, como o review pediu |
| Não regride a volta 1 (release no meio do nome é item) | `test_release_no_meio_do_nome_e_item`, `test_pr_de_homolog_main_e_release_nao_e_item` | `release-p…` é item (`\d` exige dígito) | passaram |

## Provas
- Módulo: `python3 -m unittest tests.test_forge_contador`: 74 testes, OK.
- Vermelho: `bin/forge-testes --vermelho a6527606 --modulos test_forge_contador`: `contagem: não prova (passa na base)=73; prova (asserção)=1` (o 1 é o teste novo).
- Mutantes (`--base a6527606`, `base=a652760660440012e54c57869965e12d2623aad7 rev=ad78116cd13c`): os 7 mutantes de `tests/mutantes/v049-metrica-inicio-develop-3.json` `morreu`, nenhum sobrevivente; o do delta (volta ao `$` no fim) morreu em `bin/forge-contador:24`. A linha de guarda mudada (24) tem três mutantes (release sem dígito, release-x, volta ao `$`).
- Mutação grande: vale pelo CI do head (`mutação (specs do diff)`, 4 specs, `pass`).
