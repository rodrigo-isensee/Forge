---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ln-objetos-git-escrita
commit: fb810effb0807682a044b7877d307d758948b779
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048-ln-objetos-git-escrita (E14.1251, PR 1124, revalidação da volta 2)

- ci: fb810effb0807682a044b7877d307d758948b779 verde

`gh pr checks 1124` no head fb810eff (run 46790771908): suíte 1 a 10 de 10 (python 3.12), teto de pulados, instalação e python 3.14, verificações longas, passos, pareceres e árvore já provada, todos pass. Só `bateria (espera parecer)` e `catraca (espera rótulo)` pendem, como esperado. Suíte inteira não rerrodada.

Escopo: delta a9dd249d..fb810eff no domínio do QA: `hooks/conformidade.py` (o `cd` sem alvo), `tests/test_doutor_objetos_vazios.py`, `tests/mutantes/v048-ln-objetos-git-escrita-{3,4}.json`.

## Revalidação do achado da volta 2
| Achado | Estado | Prova |
|---|---|---|
| S6 da segurança e S1 do review: `cd` sem alvo vai ao HOME e a escrita relativa cai em `.gitconfig`, `.claude.json`, ordens do dono | fechado | `pasta_do_cd` devolve `Path.home()` para `cd`, `cd --` e `cd -P` sem pasta; `cd -` e `pushd` sem alvo seguem na pasta atual |

## Obrigações do delta → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| as três formas da S6 (`cd && echo >> .gitconfig`, `cd && … ordens-em-vigor.md`, `cd; rm .gitconfig`), a S1 do review (`cd && echo x > .claude.json`, mensagem cita `~/.claude.json`), `cd --` e `cd -P` recusam (rc 2); o `.gitconfig` do HOME não é criado | `test_escrita_no_home_depois_do_cd_sem_alvo_recusa` | cd sem pasta = HOME | passou |
| controles `cd - && …`, `pushd && …`, `cd docs && …` livres (rc 0) | mesmo teste | cd sem destino conhecido segue na pasta; cd para pasta comum não vira HOME | passou |

Módulo `tests.test_doutor_objetos_vazios` rodado local no head: `Ran 23 tests in 18.135s ... OK`.

## Mutantes (M23, M25 e M28 conferidos; delta M23 a M28)
`bin/forge-mutante` dos quatro specs, `--base a9dd249d1e27… --processos 4`; linha `base=a9dd249d1e27dac0570615bde862d09b873a3e7f mb=a9dd249d1e27dac0570615bde862d09b873a3e7f rev=fb810effb0807682a044b7877d307d758948b779`. Todos morreram, sem sobrevivente nem sem veredito:
```
M23 · morreu · hooks/conformidade.py:2718
M24 · morreu · hooks/conformidade.py:2779
M25 · morreu · hooks/conformidade.py:2719
M26 · morreu · hooks/conformidade.py:2716
M27 · morreu · hooks/conformidade.py:2649
M28 · morreu · hooks/conformidade.py:2721
```
M28 (a troca do HOME por `pasta`, a linha nova) morre pelo teste novo. As duas specs reescritas (M23 e M25) acompanham as linhas reformatadas e morrem.
`bin/forge-mutante --cobertura --base bac0f029…`: 2715, 2719, 2721, 2779, 2791 e 2793 `coberta`; 2716 e 2676 `isenta` (atalho de custo, equivalente, justificativa aceita). Nenhuma condição sem mutante.

Vermelho antes do verde: o teste novo cai sem a regra (M28 troca a linha do HOME e o teste falha); `forge-testes --vermelho` não foi rodado, a prova é o mutante.
