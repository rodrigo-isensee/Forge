---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-cache-outra-versao
commit: f692b0a9dc30b74983b53452b9ecce303dc65884
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049, E1.3344 (PR 1659, cache de versão gravado por outra versão do plugin)

- ci: f692b0a9dc30b74983b53452b9ecce303dc65884 verde

Lido no `gh pr checks 1659` com o PR nesse head, antes dos pareceres de review e segurança entrarem na branch: tudo verde, fora `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Achados

- A1 (recomendado) bin/forge-check:13646 · o ruído pode passar do dia seguinte: sem rede o doutor mantém o registro antigo e o aviso segue até uma consulta dar certo; o critério de reversão do PR dispararia à toa. Reproduzido com o doutor e a consulta falhando.
- A2 (recomendado) bin/forge-check:13625 · com duas cópias de estado, uma em dia e outra com cache velho de outra versão, passa a avisar, e a cópia onde não abre sessão não regrava o cache. Visto na matriz base x head; nenhum teste fixa o caso. Nada bloqueia.

## Critério → teste → resultado

Critérios: casos (a) a (d) do brief do PR-1d e a linha V1.5 dos ataques.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| (a) cache de outra versão com atraso: avisa, rc e saída iguais, sem a frase de bloqueio | `test_cache_de_outra_versao_avisa_e_nao_bloqueia` (`pr`, `brief gerar`, `docs`, `entrega`) | aviso, nunca bloqueio | passou; vermelho na base |
| (b) mesma versão e em dia: silêncio | o mesmo teste (controle) e `test_l5_nao_defasado` | `atual` igual à cópia | passou |
| (c) outra versão numa cópia e atraso provado na outra: bloqueia | `test_atraso_provado_na_outra_copia_bloqueia` | as duas ordens | passou |
| (d) no Forge nada muda | `test_no_forge_o_cache_nao_e_lido` | o cache não é lido | passou |
| V1.5 outra versão nunca sai calada | `test_l6_cache_de_outra_versao`, `test_l6_versao_mais_nova_que_a_copia`, `test_clone_l1_l2_l5_l6`, `test_diz_as_duas_versoes_no_projeto_e_no_clone` | mais velha e mais nova | passou; vermelho na base |
| `defasado` falso e verificação desligada não mudam | `test_nao_defasado_de_outra_versao_segue_calado`, `test_desligada_segue_com_o_texto_de_sempre` | ramos vizinhos | passou |

## Nenhum bloqueio vira aviso

Matriz própria fora da árvore, `avaliar_versao` da base contra a do head: 15 estados de cache em duas cópias, todos os pares, com a verificação ligada e desligada (450 pares), em `pr`, `brief selar` e `status`.

- Mudança única: de silêncio para aviso, em 56 pares, todos com a verificação ligada.
- Bloqueio que deixou de bloquear: 0.
- O motivo no código: o ramo mudado só devolvia `ok` ou `erro`, e `correcao` e `atrasada` continuam acima de `erro` na escolha entre cópias.
- O hook `parecer` só age no bloqueio; segue mudo neste caso.

## Ruído declarado

Aceito, sem bloquear. Depois de atualizar no mesmo dia, o aviso é verdadeiro (o registro não prova nada da cópia nova), não muda rc nem saída e some quando o doutor consulta de novo. O limite "até o dia seguinte" vale só com rede (A1):

```
sem rede, dia seguinte: ('erro', 'o cache .forge/run/versao-nova é de outra versão do plugin (1.0.0; a em uso é 1.0.1)')
com rede: ('ok', '')
```

## Cenários e resultado real

`python3 -m unittest tests.test_vd3_sem_marca tests.test_atualizar_tolera_correcao`: 45 testes, OK. `python3 -m unittest tests.test_forge -k cache`: 9 testes, OK. `tests.test_forge.FerramentaDefasadaNoProjeto`: 10 testes, OK. A suíte inteira é a do CI do head.

### Vermelho antes do verde

`bin/forge-testes --vermelho 5a6daa60932a9609f83982c5ba31208f1f7e1008 --modulos test_vd3_sem_marca`:

```
vermelho: base=5a6daa60932a head=f692b0a9dc30 módulos=test_vd3_sem_marca (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-versao-cache-outra-versao.md
mantidos no HEAD: tests/mutantes/v049-versao-cache-outra-versao.json, tests/test_forge.py, tests/test_vd3_sem_marca.py
contagem: não prova (passa na base)=37; prova (asserção)=4
```

Com `test_forge` junto, a rodada passou do teto de 10 min e foi encerrada sem veredito. O teste novo dele rodou à mão: cópia do head em `$TMPDIR` com o `bin/forge-check` da base, `python3 -m unittest tests.test_forge.FerramentaDefasadaNoProjeto`: `Ran 10 tests`, `FAILED (failures=4)`, os quatro subtestes do teste novo por falta do aviso. No head: OK.

### Mutantes

`bin/forge-mutante tests/mutantes/v049-versao-cache-outra-versao.json`, rev f692b0a9dc30: quatro de quatro mortos (`bin/forge-check:13646`, três guardas: voltar a calar, bloquear em vez de avisar, perder o texto da verificação desligada; `bin/forge-check:13644`, a comparação de versão). O semáforo saiu 3 dentro do sandbox e a ferramenta seguiu sem a vez, com folga na máquina. `bin/forge-mutante --cobertura --base 5a6daa60932a9609f83982c5ba31208f1f7e1008`: nenhuma condição sem mutante listada.

`forge-check docs --base develop`: `docs: ok`.

### Janela de carga

`cpu.pressure` não existe; `cpu.stat`: `usage_usec` 120480571061 às 09:45 e 122758035668 às 10:00 (`nr_throttled` 141154, `throttled_usec` 9508937081 no fim).

Acessibilidade e E2E: não se aplicam (saída de linha de comando).
