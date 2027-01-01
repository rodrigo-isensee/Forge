---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-item-de-lista
commit: 4fd897516a4d40f7adb5314d16f216c547ce25a4
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052 E900.1532, PR 2061 (a catraca pede o rótulo quando sai item de lista)

Rodada 1, no head `6ba82e795`: reprovado. Os casos básicos do brief passavam, mas duas formas comuns de tirar item de uma lista que alimenta teste saem sem violação, contra o que o fragmento do changelog promete. O PR só aperta: o que falta é alcance, não há regressão.

CI da rodada 1: verde no head `6ba82e795`. O veredito atual está em "Rodada 2", no fim.

## Achados (fechados na rodada 2)
- A1 (bloqueante) tests/catraca.py:944 · Lista em variável local do teste (`casos = [..]` e `for c in casos` com assert) não é lida: tirar item passa em todas as regras. Há 103 laços assim em tests/. O fragmento promete a lista que um laço do módulo percorre. Ler as locais de função.
- A2 (bloqueante) tests/catraca.py:926 · Caso em tupla vale só pela 1ª constante, mesmo repetida: trocar ('git','reset') por ('git','status') passa em todas as regras, contra o "mesmo com item novo no lugar". Só usar o nome quando ele for único na lista.
- A3 (recomendado) tests/catraca.py:955 · Lista escrita no `for` cujo assert está num ajudante (`self.confere(x)`) não conta: tirar item passa. Há 386 laços literais que chamam método de `self` sem assert no corpo. Contar o laço dentro de `test_*`, ou dizer o limite no fragmento.
- A4 (recomendado) tests/catraca.py:932 · Lista dentro de caso em tupla (`[('g', ['a','b'])]`, percorrida por um 2º laço) não é lida: tirar 'b' passa. Só o valor de dicionário recebe a descida; descer também nos demais campos da tupla.

## Sondas (rodada 1)
- S1 · tirar item de lista, tupla, conjunto e dicionário · espera: acusa · obtido: acusa nos quatro
- S2 · reordenar, acrescentar, mover para outra lista percorrida · espera: passa · obtido: passa
- S3 · esvaziar a lista; apagar a lista inteira · espera: acusa sem estourar · obtido: acusa 'a' e 'b'
- S4 · lista vazia na base e nos dois lados · espera: passa · obtido: passa
- S5 · erro de sintaxe e byte nulo no head · espera: sem estouro, acusa os itens da base · obtido: acusa, sem estouro
- S6 · erro de sintaxe na base, ou nos dois lados · espera: sem estouro · obtido: passa
- S7 · item que é caminho de arquivo apagado no PR · espera: passa · obtido: passa
- S8 · o mesmo caminho só renomeado, ou só mudado · espera: acusa · obtido: acusa nos dois
- S9 · caminho renomeado e reescrito por inteiro (o git vê apagado e novo) · espera: registro · obtido: passa
- S10 · `@pytest.mark.parametrize` com item a menos · espera: registro · obtido: passa
- S11 · constante dentro de `if` no módulo · espera: registro · obtido: passa
- S12 · constante importada de outro módulo, com item a menos na origem · espera: registro · obtido: passa
- S13 · laço que passa a percorrer `L[:1]` · espera: registro · obtido: passa
- S14 · argumento trocado em chamada que gera a constante (`git log -1` por `-2`) · espera: passa · obtido: acusa o item '-1' (alarme falso, pede rótulo)
- S15 · a regra nos 60 últimos commits first-parent da base · espera: poucos alarmes · obtido: nenhuma violação

## Critério → teste → resultado
| Critério (brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 tirar de lista, tupla, conjunto e dicionário acusa | `test_item_tirado_barra`, S1 | um item a menos | passou no básico; falha em A1, A2, A4 |
| CA-2 reordenar, acrescentar e mover passa | `test_o_que_nao_tira_item_passa`, S2 | mesma quantidade ou mais | passou |
| CA-3 caminho apagado passa; renomeado ou mudado, não | `test_arquivo_citado_apagado_no_pr_leva_o_item`, `test_arquivo_citado_so_renomeado_ou_mudado_nao_solta_o_item`, S7, S8 | apagado contra renomeado | passou (ver S9) |
| CA-4 sintaxe, lista vazia e lista apagada não estouram | `test_modulo_ilegivel_no_head_barra`, S3 a S6 | vazio, ilegível | passou |

## Cenários e resultado real
- Módulo do item, `python3 -B -m unittest tests.test_catraca_item_de_lista`: `Ran 17 tests in 22.904s`, `OK`.
- Sondas: repositórios descartáveis no scratchpad, chamando `regra_itens_de_lista`; S de A1 e A2 também com `_violacoes_das_regras` (todas as regras), que devolveu lista vazia nos dois.
- Contagens de A1 e A3: leitura por AST de `tests/` neste head. A2: além das constantes, há 82 laços literais com assert e 1ª constante repetida (260 itens).
- As sondas S9 a S13 ficam fora do que o texto da regra promete; não viram achado.
- Custo: `itens_percorridos` nos 632 módulos de `tests/` levou 8,8 s; a regra lê só os módulos tocados.

### Vermelho antes do verde
`bin/forge-testes --vermelho 6b14f75df2db2f88cda0cb64f43b805653e339ee --modulos test_catraca_item_de_lista`:

```
vermelho: base=6b14f75df2db head=6ba82e795ab4 módulos=test_catraca_item_de_lista (restrito por --modulos)
revertidos à base: changelog.d/v052-catraca-item-de-lista.md, tests/catraca.py
contagem: não prova (passa na base)=3; prova (API ausente)=1; prova (asserção)=12; prova (exceção)=1
```

Os três que passam na base guardam o que deve continuar passando.

### Mutantes
- As três specs (35 mutantes) passaram no CI deste head, jobs `mutação (specs do diff)`; não rodei de novo.
- `bin/forge-mutante --cobertura --base 6b14f75df2db2f88cda0cb64f43b805653e339ee`: rc=0, nenhuma condição mudada sem mutante (`rev=6ba82e795ab4d28273884b46fcaffe11757be608`).

### CI
Check-runs do head: todos `success` ou `skipped`, as dez partes da suíte inclusive; só `bateria (suíte verde, falta parecer)` em espera. Faltam os status de parecer e de rótulo. A suíte inteira não foi rodada aqui.

### Não testado
Rodada como root; Python 3.14 e projetos instalados só pelo CI. Acessibilidade e E2E: não se aplicam.

## Na volta
Testes que faltam: item a menos em lista local de `test_*`; troca de caso com a 1ª constante repetida. Os dois precisam ficar vermelhos no head atual.

## Rodada 2: head 4fd897516a4d40f7adb5314d16f216c547ce25a4

Aprovado. Só o delta `6ba82e795..4fd897516`.

- ci: 4fd897516a4d40f7adb5314d16f216c547ce25a4 verde

afrouxamento real: nenhum contra a base: nenhum controle da `develop` sai ou muda. Contra o head reprovado, a regra ficou mais estrita (lista local, caso repetido, módulo novo e arquivo apagado). O ramo que recusava a falha do `git` ao listar os apagados saiu junto com essa consulta, e o teste dele também.

### Achados da rodada 1
| Achado | Situação | Evidência |
|---|---|---|
| A1 lista local | fechado | S16; `test_lista_local_do_teste` falha em `6ba82e795` |
| A2 caso repetido | fechado | S17; `test_nome_de_caso_repetido_compara_o_caso_inteiro` falha em `6ba82e795` |
| A3 assert no ajudante | fechado como limite declarado no fragmento ("laço com asserção à vista") e no corpo do PR | S18 |
| A4 lista dentro do caso | fechado | S19; `test_lista_dentro_do_caso` falha em `6ba82e795` |

Nenhum achado novo.

### Critério mudou
CA-3 dizia "caminho apagado passa". Agora o item que cita arquivo apagado também pede o rótulo. Motivo: o brief do conserto (E900.1536) autorizou restringir a exceção ou tirá-la, e o autor a tirou. O corpo do PR diz isso, e a mudança só aperta.

### Critério → teste → resultado
| Critério (brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 tirar item acusa | `test_item_tirado_barra`, `test_lista_local_do_teste`, `test_nome_de_caso_repetido_compara_o_caso_inteiro`, `test_lista_dentro_do_caso` | um item a menos | passou |
| CA-2 reordenar, acrescentar e mover passa | `test_o_que_nao_tira_item_passa`, `test_caso_que_passa_a_repetir_o_nome_nao_acusa_nem_esconde` | mesma quantidade ou mais | passou |
| CA-3 alterado: arquivo apagado ou renomeado não solta o item | `test_arquivo_citado_apagado_ou_renomeado_no_pr_nao_solta_o_item` | apagado e renomeado | passou |
| CA-4 ilegível, vazio e lista apagada não estouram | `test_modulo_ilegivel_no_head_barra`, `test_item_fundo_demais_no_head_barra_sem_cair`, S24 | ilegível, fundo demais | passou |

## Sondas
- S16 · item a menos em lista local (lista, tupla com `enumerate`, `items()`, `+=`, método com `subTest`) · espera: acusa · obtido: acusa nas cinco
- S17 · caso de 1ª constante repetida trocado ou tirado, também em lista local e em valor de dicionário · espera: acusa · obtido: acusa; reordenar passa
- S18 · laço local que só chama ajudante · espera: passa (limite declarado) · obtido: passa
- S19 · item a menos na lista dentro do caso em tupla · espera: acusa · obtido: acusa
- S20 · dois módulos saem e um novo cobre o item comum uma vez só · espera: acusa um · obtido: acusa um
- S21 · módulo novo com todos os itens; módulo renomeado sem mudar · espera: passa · obtido: passa
- S22 · item que cita arquivo apagado · espera: acusa · obtido: acusa
- S23 · lista local percorrida sem asserção; mesmo nome em outra função; nome que se cita · espera: passa sem estouro · obtido: passa
- S24 · expressão funda demais no head · espera: sem estouro, acusa os itens da base · obtido: acusa, sem estouro
- S25 · argumento trocado em variável local que gera a lista percorrida · espera: acusa (limite declarado) · obtido: acusa

## Os 30 últimos PRs
A regra deste head, nos 30 últimos commits first-parent de `origin/develop` (topo `5f1056e94`), acusa só o #2058 e o #2034. Concordo com a aceitação, depois de ler os dois diffs:
- #2034: `['--laco']` saiu dos casos que o `--disparo` recusa, e o `bin/forge-fechar` do mesmo merge passou a aceitar essa combinação. Perda real, junto com o comportamento.
- #2058: `TEXTO` e `AFETADOS` deixaram de ser conferidos pela presença, e fora do Forge a ausência deles já não é conferida; o brief deixou de pedi-los. Ressalva: o acusado `CATRACA` saiu do laço, mas continua conferido por `saida.count(CATRACA) == 1`; para esse item o alarme é falso.

A regra lendo os módulos de `tests/` inteiro levou 15,6 s (17530 itens); no PR ela lê só os módulos tocados.

## Cenários e resultado real
- `python3 -B -m unittest tests.test_catraca_item_de_lista`: `Ran 20 tests`, `OK`.
- Sondas: repositórios descartáveis no scratchpad, chamando `regra_itens_de_lista` deste head.
- Contra a base, `bin/forge-testes --vermelho 6b14f75df2db2f88cda0cb64f43b805653e339ee --modulos test_catraca_item_de_lista`: `contagem: não prova (passa na base)=3; prova (asserção)=16; prova (exceção)=1`.

### Vermelho antes do verde (contra o head reprovado)
`bin/forge-testes --vermelho 6ba82e795ab4d28273884b46fcaffe11757be608 --modulos test_catraca_item_de_lista`:

```
vermelho: base=6ba82e795ab4 head=4fd897516a4d módulos=test_catraca_item_de_lista (restrito por --modulos)
revertidos à base: changelog.d/v052-catraca-item-de-lista.md, tests/catraca.py
contagem: não prova (passa na base)=14; prova (asserção)=6
```

### Mutantes
- `bin/forge-mutante --cobertura --base 6b14f75df2db2f88cda0cb64f43b805653e339ee`: rc=0.
- Com `--base 6ba82e795ab4d28273884b46fcaffe11757be608` (head que reprovei, não aprovado) sai rc=1: lista `apagada` para duas linhas removidas (967 `falhou` e 932 `valor`, da exceção que saiu). Não é condição nova sem mutante.
- Specs: 12, 14 e 16 mutantes (42); os três jobs `mutação (specs do diff)` passaram no CI deste head. Não rodei de novo.

### Não testado
Rodada como root; a suíte inteira fica com o CI. Acessibilidade e E2E: não se aplicam.
