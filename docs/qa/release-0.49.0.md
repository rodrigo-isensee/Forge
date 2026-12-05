---
tipo: qa
contrato: 1
pedido: release-0.49.0
branch: melhoria/v049-release-0490
commit: 7d0f2660dd60460e2dee6267190198d778d026bd
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: marca da 0.49.0 e leva inteira contra a main (E1.506, head 7d0f2660)

Passada única sobre `origin/main...7d0f2660` (135 arquivos, +5062 -127; 20 merges #1201 a #1223). Sem teste local de suíte, sem mutante e sem placar (ordem do dono: mutação grande só no CI).

## Achados
- A1 (recomendado) .github/workflows/ci.yml:1 · O CI do PR não mede mutação (só o diário, fatia do dia, na main) e o diário da main falha nas 6 últimas rodadas concluídas por mutantes "sem veredito" em hooks/conformidade.py; a leva fica sem placar de mutação medido.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CI do PR 1225 verde no head | `gh pr checks 1225`: todos os checks do head 7d0f2660 em pass (suíte 10 partes, bateria, catraca, instalação 3.14, teto de pulados); `check-runs` com 0 failure; só `bateria (espera parecer)` pendente por desenho | head igual ao Revisar-sha (`headRefOid` = 7d0f2660) | passou |
| Versão nos dois manifestos = CHANGELOG | `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` = 0.49.0; `## [0.49.0] - 2026-12-05` | manifestos iguais | passou |
| `changelog.d/` sem fragmentos | `bin/forge-changelog conferir-release`: `ok: changelog.d/ sem fragmentos pendentes` (só README.md) | nenhum fragmento sobra | passou |
| Placar de mutação da leva | ver abaixo | n/a | não medido |
| Testes mudados pela leva sem enfraquecer | ver abaixo | asserção, skip, mínimo | passou |

## Placar de mutação: o que vale
- **Pelo CI:** o `ci.yml` do PR não roda `forge-mutante`; só o `diario.yml` roda uma fatia por dia, na main, e não sobre este head. O diário da main falhou em 28/11, 29/11, 30/11, 01/12, 03/12 e 04/12 (o de 05/12 estava em andamento); no de 04/12 os mutantes de `tests/catraca.py` morreram e os de `hooks/conformidade.py` (I173 a I176) saíram "sem veredito", o que derruba o job. Isso é anterior à leva e não mede o diff dela.
- **Placar local da E1.497** (mortos=40, sobreviveu=0, sem-veredito=1): não vale como medida da leva. Foi a soma de duas rodadas, ambas recusadas com rc 2 por carga 7,05 em 4 CPUs (ERRO-JARVIS do próprio pedido, 05/12 11:20), e traz 1 sem veredito. Vale só como indício; a medida da leva fica "não medido" até um CI que rode mutação sobre o diff.
- Os `tests/mutantes/*.json` editados pela leva (13 specs) só realinham o trecho `de`/`para` ao código refatorado (mesma guarda, mesmos testes que devem cair); nenhum mutante saiu nem perdeu teste da lista.

## Testes que a leva mudou: sem enfraquecer
Conferido linha a linha em `git diff origin/main...HEAD -- tests` (21 arquivos novos e 29 mudados em tests/, contando specs de mutantes; os de `tests/test_*.py` mudados: 18). Asserções removidas, todas trocadas por equivalente igual ou mais forte:
- `tests/test_fechar_rascunho.py`: o merge deixa de ser o item logo após o `pr ready` e passa a ser o primeiro depois de filtradas a leitura de check-runs e a releitura do PR (FECHAR-READY-ANTES-DA-CATRACA, E1.347). Afrouxa a posição, mas o filtro é estreito (`/check-runs?`, `gh pr view `) e o `--match-head-commit {sha}` segue exato.
- `tests/test_forge_mutante.py`: o teste que exigia rc 0 passa a simular `/proc` com folga e `FORGE_NPROC=4` (E1.358) e a mostrar a saída na falha; mais estrito (o rc 0 fica independente da carga da máquina).
- `tests/test_testes_tocados.py`: o mapa de `bin/forge-mutante` ganha `test_forge_mutante_teto` nas três expectativas; só soma módulo.
- `tests/test_forge_pareceres.py`, `tests/test_meta85_entrega.py`, `tests/test_conferencia_dois_pedidos.py`: removem poucas linhas, repostas com variantes (reformatação e reescrita de asserção de URL e de status) e somam 177, 30 e 27 linhas de teste novo; o `ambiente_limpo` sai de um import e entra reformulado.
- `tests/catraca.py` (`regra_testes_afrouxados`, `aprovado_com_a_base`, mensagem de espera do rótulo): código de controle, coberto pelos testes novos do pedido; `PROTEGIDOS` não mudou.
- Sem `skip`, `skipTest` ou `expectedFailure` somados no diff (`grep` nas linhas `+` só acha texto de parecer que diz que não há).
- Teto de pulados do CI (python 3.12) passou; `tests/mutantes/` tem 1552 arquivos.

## Cenários e resultado real
- Não rodei suíte local: vale o check-run `bateria` do mesmo sha (CI 47530288304, 6m3s, tudo pass), conforme `R-QA`.
- Vermelho antes do verde e mutação por pedido ficam com os pareceres de cada item da leva (#1201 a #1223); esta passada é da marca e do conjunto.
- Falta de parecer no `bateria (espera parecer)`: este parecer, junto aos de review, devops e segurança, é o que o libera.

- ci: 7d0f2660dd60460e2dee6267190198d778d026bd verde
Lido nos check-runs do sha 7d0f2660 (gh api): 21 concluídos em success (suíte 3.12 partes 1 a 10, bateria 3.14, passos, pareceres, verificações longas, catraca, catraca (conferência), instalação 3.14, teto de pulados, árvore já provada); sem suíte local e sem mutante.
