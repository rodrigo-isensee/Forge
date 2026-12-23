---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-conferir-spec-do-arquivo
commit: f883757d41d1a44f206074b9e8bb32d1df988709
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, E1.3455 (PR 1678, `--conferir --base` confere as specs do arquivo tocado)

Reprovado só por falta de prova: dois mutantes cujos testes mudaram não rodaram no CI deste head. Nenhum defeito de comportamento achado.

Há afrouxamento real: **não**. O diff só acrescenta specs à conferência; nada sai de `docs/regras/` nem de `tests/config.json`. Os dois testes ajustados deixam de aceitar a spec envelhecida por um arquivo que o próprio diff toca, que é o comportamento pedido.

- ci: f883757d41d1a44f206074b9e8bb32d1df988709 verde
  `gh pr checks 1678` antes dos pareceres: tudo concluído e verde, fora `bateria (espera parecer)`, pendente.

## Achados
- A1 (bloqueante) tests/mutantes/v049-mutante-arvore.json:27 · o teste que mata este mutante mudou e a spec não rodou no CI do head (run 51364505665 só rodou as 4 specs do diff). Sem prova de que morre; pedir a rodada no CI, com a saída.
- A2 (bloqueante) tests/mutantes/v049-mutante-ancora-trecho-do-dono-2.json:6 · o teste que mata este mutante mudou e a spec não rodou no CI do head. Sem prova de que morre; pedir a rodada no CI, com a saída.

## Como atender A1 e A2
O job de mutação do CI roda as specs que o PR adiciona ou edita. O autor inclui as duas specs no diff (ajuste válido, sem afrouxar mutante) e junta tudo num envio só (`R-CI`). Os demais mutantes das duas specs rodam junto: sobrevivente também bloqueia. Não rodei à mão: o brief reserva a mutação ao CI.

Pela leitura do código, os dois devem morrer (no primeiro, a spec velha da base entra pela árvore e o teste vê saída 1; no segundo, a spec de arquivo não tocado entra pelo trecho). Isso é análise, não prova.

## Critério → teste → resultado
| Critério (E1.3447) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Spec fora do diff, de arquivo tocado, é conferida | ataque 1 e cenários 1 e 7 | trecho 0 e 2 vezes | passou |
| Apagado e renomeado contam | ataque 2 e cenários 2, 3 e 3b | arquivo ausente; árvore e commit | passou |
| Spec alheia quebrada não vira silêncio | ataque 4 e cenário 4 | JSON, tipo, UTF-8, 64 KiB, `\r`, link | passou |
| Arquivo não tocado fica fora | testes ajustados e cenários 5 e 8 | spec velha já na base; merge da base | passou |
| Um comportamento, até 150 linhas | `git diff --stat` | `bin/forge-mutante` +34 −5 | passou |
| Não afrouxa | leitura do diff | n/a | passou |

## Cenários e resultado real
Repositórios temporários no scratchpad, `--conferir --base`, com a ferramenta da base `4a1ecb57` e a do head `f883757d`; sem `--rev` e com `--rev HEAD` onde cabe. Nenhum teste nem mutante é executado por esse modo.

| Cenário | Base | Head |
|---|---|---|
| 1. commit reescreve o trecho de spec antiga fora do diff | 0 | 1, com spec e mutante |
| 2. arquivo renomeado | 0 | 1 |
| 3. arquivo apagado por `git rm` | 0 | 1 |
| 3b. apagado só na árvore, sem `--rev` / com `--rev HEAD` | 0 / 0 | 1 / 0 |
| 4. spec alheia quebrada, diff só no README: JSON, lista, sem mutantes, fora do UTF-8, acima de 64 KiB, `\r` solto, aninhamento fundo, link simbólico | 0 | 2, com o nome da spec |
| 4b. spec quebrada antiga, diff só de spec | 0 | 0 |
| 4c. spec quebrada no próprio diff | 2, sem o nome | 2, com o nome |
| 5. só o README muda | 0 | 0 |
| 6. arquivo reescrito e spec antiga apagada no mesmo diff | 0 | 0 |
| 7. trecho duplicado no arquivo | 0 | 1 |
| 8. arquivo mudado só na base, trazida por merge | 0 | 0 |
| 9. `--trecho`, spec antiga envelhecida pelo diff | 0 | 1 |
| cópia do repositório, `--base 4a1ecb57 --rev HEAD` | 0 | 0 |

A saída 2 por spec alheia quebrada com arquivo sem relação (cenário 4) é o declarado no PR e na docstring.

## Vermelho antes do verde
`bin/forge-testes --vermelho 4a1ecb57dcc7cbfe71212c769d666bd457d1c10c --modulos test_forge_mutante`, saída 0:
```
vermelho: base=4a1ecb57dcc7 head=f883757d41d1 módulos=test_forge_mutante (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-conferir-spec-do-arquivo.md
tests.test_forge_mutante.Conferir.test_ataque_1_trecho_reescrito_por_commit_sem_spec_no_diff_sai_1 · H=ok · B=falha · prova (asserção)
tests.test_forge_mutante.Conferir.test_ataque_2_arquivo_apagado_ou_renomeado_sai_1 · H=ok · B=falha · prova (asserção)
tests.test_forge_mutante.Conferir.test_ataque_3_sem_rev_le_a_arvore_e_com_rev_o_commit · H=ok · B=falha · prova (asserção)
tests.test_forge_mutante.Conferir.test_ataque_4_spec_alheia_invalida_ou_ilegivel_sai_2_com_o_nome · H=ok · B=falha · prova (asserção)
tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=232; prova (asserção)=5
```
Os testes da isenta/id repetido da spec alheia e do id repetido no `--trecho` passam na base: guardam o limite do comportamento novo, e quem os prova é a mutação.

## Mutação
No CI, sobre o merge de teste `f9d894c9` (head + develop `c2333d47`), todos morreram, sem sobrevivente nem "sem veredito":

| Spec | Job | Mortos |
|---|---|---|
| `tests/mutantes/v047-specs-conferidas.json` | 158693254448 | 8 de 8 |
| `tests/mutantes/v049-conferir-spec-do-arquivo.json` | 158693254499 | 8 de 8 |
| `tests/mutantes/v049-conferir-spec-do-arquivo-2.json` | 158693254527 | 8 de 8 |
| `tests/mutantes/v049-mutante-ancora-trecho-do-dono.json` | 158693254453 | 8 de 8 |

`bin/forge-mutante --cobertura --base 4a1ecb57` (estático): saída 0; as linhas de condição mudadas (1315, 1316, 1317, 1319, 1327, 1385, 1404, 1410) têm mutante declarado. Lista conferida contra o diff: sem guarda mudada a descoberto.

Fora do CI do head: `tests/mutantes/v049-mutante-arvore.json` e `tests/mutantes/v049-mutante-ancora-trecho-do-dono-2.json` (A1 e A2).
