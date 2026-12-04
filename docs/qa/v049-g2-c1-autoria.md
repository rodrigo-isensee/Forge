---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c1-autoria
commit: 7ae428fe13c1c0b56a27f756658972508ad1b145
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v049-g2-c1-autoria (PR 1161, E1.80, revalidação da volta 1)

- ci: 7ae428fe13c1c0b56a27f756658972508ad1b145 verde

Revalidação só do delta `300ad7e8..7ae428fe` (`forge-check parecer delta`: `hooks/conformidade.py`, `tests/test_conformidade_pareceres.py`, `tests/apoio_volta_unica.py`, specs de mutantes, prova do corpus). O A1 da 1.ª rodada (ancestral como destino) está corrigido; o bug `docs/qa/bugs/v049-c1-cp-diretorio-acima.md` está resolvido.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: `cp -r`/`-a`/`-rT`, `rsync`, `tar -C` com destino ancestral de `run/` recusam | `PeloTerminal` e `PeloTerminalNoForge.test_autoria_jsonl_ancestral_como_destino` | pai de `run/`, pasta com `.forge/run` | passou; vermelho na base |
| A2: link, `cp -l`, link simbólico e `link` com o registro como origem recusam para todo papel (jarvis incluso) | `PeloTerminalNoForge.test_autoria_jsonl_link_com_o_registro` | origem do link | passou; vermelho na base |
| A2: escrita por elo físico preexistente recusa (`>>`, `tee -a`, Write); outro arquivo com 2 nomes segue livre | mesmo teste | mesmo inode; `st_nlink` | passou |
| A3: `git clean -x`/`-X` que alcança o registro recusa; `-fd` e `-fdx notas` livres | `test_autoria_jsonl_ancestral_como_destino` | `-x` e pasta alcançada | passou |
| Alvo ilegível não vira erro interno | `test_autoria_jsonl_trava_na_sessao_do_forge`, `test_hooks...falha_fechado` (M17) | `OSError` do stat | passou |
| Escrita direta no registro segue barrada (1.ª rodada) | `test_autoria_jsonl_trava_na_sessao_do_forge` | destino resolvido | passou |

## Sondas (nos testes)
Cada sonda do d034443 está citada em comentário no teste (review S1 a S3, segurança S1 a S4) e entra na lista `barra` ou `libera`; os 4 testes do delta e o da 1.ª rodada rodam verdes (4 testes, OK, 9 s). Os contornos que o meu parecer anterior listou (`cp -r notas/run .forge/`, `cp -a`, `cp -r notas/. .forge/`, `rsync -a notas/ .forge/`, `.forge/../.forge/`) estão todos na lista `barra`. Mutante manual extra: tirar só a chamada `registro_abaixo` da extração (`tar -C`) derruba o teste (morreu; árvore restaurada).

## Vermelho antes do verde
`bin/forge-testes --vermelho 300ad7e8 --modulos tests.test_conformidade_pareceres`: os 3 testes novos `prova (asserção)` na base (`PeloTerminal.test_autoria_jsonl_ancestral_como_destino`, `PeloTerminalNoForge.test_autoria_jsonl_ancestral_como_destino`, `PeloTerminalNoForge.test_autoria_jsonl_link_com_o_registro`), todos `H=ok`; contagem: não prova (passa na base)=54; prova (asserção)=3. Os 54 são testes que já existiam, sem relação com o delta.

## Mutantes
Carga 3,3 a 4,4 (menor que 8). `bin/forge-mutante --cobertura --base 88c4886e...`: todas as condições mudadas estão `coberta` (linhas 2142, 2154, 2165, 2352, 3539, 3540, 4560, 4562, 4563, 4565), nenhuma sem mutante.
`bin/forge-mutante tests/mutantes/v049-g2-c1-autoria.json tests/mutantes/v049-g2-c1-autoria-2.json tests/mutantes/v049-g2-c1-autoria-3.json` (rev=7ae428fe13c1), rc=0: M1 a M17 todos `morreu`, nenhum sobrevivente, nenhum sem veredito.

## Suíte
Não rodei a suíte inteira (ordem do dono); vale o CI do head (`gh pr checks 1161`): suíte 1 a 10/10, python 3.14, instalação, verificações longas, passos, pareceres e teto de pulados verdes no head; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam este parecer e o rótulo.
