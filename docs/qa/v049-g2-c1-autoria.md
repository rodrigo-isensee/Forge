---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c1-autoria
commit: 6530a46247371908175a93bd736b969157794eea
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049-g2-c1-autoria (PR 1161, E1.101, revalidação da volta 2)

- ci: 6530a46247371908175a93bd736b969157794eea verde

Revalidação só do delta `7ae428fe..6530a462` (`forge-check parecer delta`: `hooks/conformidade.py` com `Guarda.registro_sob`, `tests/test_conformidade_pareceres.py`, `tests/apoio_volta_unica.py`, specs de mutantes, prova do corpus, changelog). O A3 (registro real sob o destino em qualquer altura) e o A4 (saída do parâmetro `acima`) do review estão fechados.

## Critério -> teste -> resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A3: `cp -r`/`rsync -a` de pasta com o registro para `..` (pai da raiz) recusa, e o efeito fora do hook deixa o registro intacto (S1 a S3) | `PeloTerminalNoForge.test_autoria_jsonl_acima_da_raiz` | ancestral acima da raiz | passou; vermelho na base |
| A3: `git clean -f -x` e `git clean -fdx ..` que alcançam o registro recusam (S5, S6) | mesmo teste | `-x` e pasta acima | passou; vermelho na base |
| Livres: `cp -r notas/x notas/forge/` (pasta `forge/` sem registro, S4), `rsync`, `git clean -fdxn` simulado (S7) | mesmo teste | `forge/` sem registro; só simulação | passou |
| Antes do primeiro registro o `tar` na raiz e as opções do catálogo seguem livres; extrator por opção recusa | `EstadoDoAgentesNoClone` (13 testes com os dois acima, OK, 31 s) | registro inexistente | passou |
| A1 e A2 da volta 1 seguem (sem o parâmetro `acima`) | `PeloTerminal*.test_autoria_jsonl_ancestral_como_destino` | pai de `run/` | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 7ae428fe13c1c0b56a27f756658972508ad1b145 --modulos tests.test_conformidade_pareceres` (rc=0): `vermelho: base=7ae428fe13c1 head=f7fbfc237b28 módulos=test_conformidade_pareceres`; `PeloTerminal.test_autoria_jsonl_acima_da_raiz` e `PeloTerminalNoForge.test_autoria_jsonl_acima_da_raiz` saem `H=ok · B=falha · prova (asserção)`; os demais, `não prova (passa na base)` (já existiam). A fixture `trava-clean-pergunta-iniciante` não existe como nome no repositório; a obrigação (limpeza antes do primeiro registro pergunta, não recusa) está no mutante M4 e em `EstadoDoAgentesNoClone`, que passam.

## Mutantes
Carga 4,2 a 5,6 (menor que 8). `bin/forge-mutante --cobertura --base 57f20a07...`: toda condição mudada está `coberta` (2154 M16, 2162 M3 e M4, 3547 M13 e M14); as `apagada` (4560 e 4562) são a remoção de `acima` e do `is_dir`, sem linha de guarda restante.
`bin/forge-mutante tests/mutantes/v049-g2-c1-autoria.json tests/mutantes/v049-g2-c1-autoria-2.json tests/mutantes/v049-g2-c1-autoria-3.json --base 7ae428fe13c1c0b56a27f756658972508ad1b145` (`base=7ae428fe13c1c0b56a27f756658972508ad1b145`, rev=f7fbfc237b28, mesmo código do `commit:`), rc=0: M2, M3, M4, M6 a M14, M16, M17 todos `morreu`; nenhum sobrevivente nem sem veredito. O M3 (`registro.parents[:3]`) prova a altura arbitrária; o M4 (`if True`) prova que só o registro que existe recusa.

## Suíte
Não rodei a suíte inteira (ordem do dono); só os afetados acima. Vale o CI: `gh run list --commit 6530a462...`: CI e Obsoletas `success`; o `Catraca` com `failure` é o que espera o rótulo. No head do PR, suíte 1 a 10/10, python 3.14, instalação, verificações longas, passos, pareceres e teto de pulados verdes; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam os pareceres e o rótulo.

## Risco aceito
Cópia para ancestral antes do primeiro registro segue livre (registrado no PR; decisão do time, fora do meu domínio de bloqueio).

## Bugs
Nenhum aberto; `docs/qa/bugs/v049-c1-cp-diretorio-acima.md` segue resolvido.
