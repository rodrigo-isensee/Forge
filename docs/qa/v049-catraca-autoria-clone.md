---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-autoria-clone
commit: bed8a7b02f3215d64c7d1ac7e7d5809bc7333c0a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049 · PR-3b autoria do parecer em clone da área (PR 1417, E1.1692, rodada 3)

- ci: bed8a7b02f3215d64c7d1ac7e7d5809bc7333c0a verde

`gh run view 49035304129` (workflow CI do `pull_request` no bed8a7b0, `conclusion: success`, sem cancelamento): suíte 1 a 10/10, instalação, árvore já provada, teto de pulados, `bateria (pareceres)`, `(passos)`, `(verificações longas)` e `(python 3.14)` passam. Ficam fora, como o brief manda, `bateria` e `catraca` (esperam parecer e rótulo do dono). O PR avançou depois só com `bf5402d6` (o parecer de review da rodada 3, só em `docs/reviews/`; confirmado por `gh api compare`), então o código e os testes revisados são os do bed8a7b0; o `gh pr checks` do bf5402d6 repete a árvore e passa igual fora dos três.

## Escopo e delta
Rodada 3, incremental: `forge-check parecer delta` sobre a9f479af..bf5402d6 lista `bin/forge-check` (`origin_do_forge` no lugar de `manifesto_do_forge`: o clone é o Forge se o `origin` dele, lido como o `publicar` o lê, é o de um clone da área; `.forge/versao`, manifesto e HEAD deixam de decidir), `tests/test_autoria_clone.py` e as specs 3b-2, 3b-3, 3b-6, 3b-7 e 3b-8. Volta só corrige o apontado: nenhum teste foi removido nem enfraquecido (o diff do arquivo de teste acrescenta três subTests, a linha `orfao` e a linha sem `origin` na paridade; nos testes existentes só muda o `origin` do projeto de `ORIGEM` para `OUTRO`, porque com o `origin` do Forge o clone da área passa a ser o Forge, como a regra nova pede). Saem 3B-M49 e 3B-M50 (a função `manifesto_do_forge` não existe mais, e nenhuma guarda ficou sem mutante); 3B-M28 volta a morrer (a casa trocada ganhou `origin` de projeto, senão o Forge decidiria antes da âncora).

Os ataques da segurança da rodada 2 (A1/N11 e A2/N8) viram testes de autoria, no `test_publicar_clone_fora_da_area_ignora_registro_proprio` (cai na base) e na paridade:
- A1/N11, S1: clone do Forge fora da área com `.forge/versao` próprio e registro forjado no `.forge/run` do clone: rc 1, "autoria: sem registro", nada publicado. Morre por 3B-M55 e M14.
- A2/N8, S2: clone em `<z>/.forge/wt/c`, HEAD órfão sem manifesto, manifesto apagado do disco, `z/.forge/versao` e registro com a `raiz` do clone: rc 1, "autoria:", nada publicado.
- O Forge de `origin` que nenhum clone da área tem segue valendo pelo manifesto: M60 morre.
- Paridade hook e `forge-check` (`test_paridade_area_e_pasta_de_controle`): linhas `com_versao` e `orfao` (esperado: não é área) e um clone da área sem `origin` que não derruba a leitura; M56, M57 e M58 morrem um por operando.

A conferência de que a decisão pelo `origin` fecha o S3 do hook e o resíduo do projeto é da segurança (`R-SEGURANCA`), fora deste parecer.

## Execução
- Carga (cgroup, sem `cpu.pressure`): `cpu.stat` no início, `nr_periods 239430`; no fim das rodadas, `nr_periods 241093`, `nr_throttled 105842` (acumulado do contêiner). O semáforo do `forge-mutante` recusou três vezes (load1/nproc 1.00, teto 0.75; a máquina é compartilhada) sem executar nada; a rodada que vale correu depois, com `load1/nproc 0.00`, repetida por laço de espera até o semáforo liberar. Nenhum mutante foi morto à mão.
- `python3 -m unittest tests.test_autoria_clone tests.test_ambiente_git`: `Ran 50 tests in 159.378s OK`, nenhum pulado.
- Vermelho, `bin/forge-testes --vermelho c47babc86d60d5988f9a417ec42c68965001ba00 --modulos test_autoria_clone`: `contagem: não prova (passa na base)=8; prova (API ausente)=2; prova (asserção)=20`, nenhum teste cai no HEAD. Os 8 são as guardas negativas já conhecidas (sessão do Forge sem `agent_id`, Bash, raiz e worktree sem registro, PreToolUse intocado, subagente na própria cópia); `test_publicar_clone_fora_da_area_ignora_registro_proprio` e `test_publicar_casa_trocada_no_ambiente_recusa` provam por asserção.
- Mutantes, `bin/forge-mutante --base a9f479af43a8530f4dcb32cd545a7fd699699127 --processos 2 tests/mutantes/v049-e1819-3b*.json` (8 specs, rc 0), linha `base=a9f479af43a8530f4dcb32cd545a7fd699699127 mb=a9f479af43a8530f4dcb32cd545a7fd699699127 rev=bf5402d6099ca1e3a3f5b12eb6ba0a06647f5c4d` (`fora do diff: 3B-M39`, de `hooks/conformidade.py`, intocado no delta): 55 `morreu`, nenhum `sobreviveu` nem `sem veredito`. Entre eles 3B-M28 (por `(erro)` com o controle verde, vale como morte), 3B-M55, M56, M57 (`(erro)` com o controle verde), M58 e M60.
- Cobertura, `bin/forge-mutante --cobertura --base c47babc86d60d5988f9a417ec42c68965001ba00`: zero linhas `sem mutante`; as linhas 1545, 1547, 1563, 1565 e 1575 do `bin/forge-check` têm mutante declarado.
- AR-4 e AR-5: `test_ambiente_git` passa; o delta não adiciona `python` nem `subprocess` ao código.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| N11 (A1): Forge fora da área com `.forge/versao` próprio não lê o registro do clone | `PublicarForaDaAreaOuRastreado.test_publicar_clone_fora_da_area_ignora_registro_proprio` (S1) | `.forge/versao` no clone | passa; cai na base; M55, M14 |
| N8 (A2): HEAD órfão e manifesto fora do disco não tiram o Forge da decisão | idem (S2) e `ParidadeDaArea` linha `orfao` | HEAD e disco do clone | passa; M23, M25, M48, M56 |
| O Forge de outro `origin` fora da área segue pelo manifesto | idem (subTest "origin que nenhum clone da área tem") | `origin` desconhecido | passa; M60 |
| Hook e `forge-check` concordam sobre a área | `ParidadeDaArea.test_paridade_area_e_pasta_de_controle` | `com_versao`, `orfao`, sem `origin` | passa; M56, M57, M58 |
| Casa trocada no ambiente recusa (A2 anterior) | `test_publicar_casa_trocada_no_ambiente_recusa` | casa do ambiente trocada | passa; M28 |
| Demais critérios da rodada 2 (publicar de clone, A1, A6, C6, link, papel, sessão do Forge) | os da tabela da rodada 2, rodados com `tests.test_autoria_clone` | os da rodada 2 | passa (50 de 50) |

Sem acessibilidade nem E2E (mudança de hook e CLI). Segurança é parecer próprio (`R-SEGURANCA`); este parecer não a declara. A D-4 da ADR 0019 (`afrouxa-regra`) e o rótulo são decisão do dono, fora do portão do QA.
