---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-gerar-cache
commit: f2d326ee571f52fe741014d5511fc732cc9979e6
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049, PR 1491 (BRIEF-GERAR-LENTO, cache e frescor do `brief gerar`, E1.2199)

Código testado: `f2d326ee` (base `b5e825e7`). O HEAD da branch só soma os pareceres de review e segurança em `docs/`. Cópia só minha em `~/.forge-contrib/wt/v049-brief-gerar-cache-qa-engineer`. O plano nasce das obrigações do pedido e do brief: cache velho nunca servido, lote recusado inteiro, saída igual à base, ramo de falha de cada guarda provado por teste e por mutantes, medida de tempo.

- ci: f2d326ee571f52fe741014d5511fc732cc9979e6 verde
- `gh pr checks 1491` no head: suíte 10/10, bateria (pareceres, passos, python 3.14, verificações longas, suíte verde), instalação, mutação das duas specs do diff, teto de pulados, árvore já provada e catraca (conferência) verdes; pendentes só `bateria (espera parecer)` e o rótulo da catraca.
- Janela de carga (cgroup, sem `cpu.pressure`; usa `cpu.stat`): 18:11 `usage_usec 98373242873`, `throttled_usec 14193395755`; 18:28 `usage_usec 101561875664`, `throttled_usec 14399406629`. Máquina carregada (load1 de 5 a 9 em 4 CPUs), então os tempos abaixo valem como razão entre base e head na mesma janela, não como absolutos.

## Achados
- A1 (bloqueante) bin/forge-check:11944 · o except de historico_do_pedido não tem teste nem mutante: tirar OSError dele sobrevive a tests.test_trilha_forge_check (16 OK) e o pedido inexistente sai com FileNotFoundError, rc=1, no lugar da recusa limpa rc=2 (R-QA, AR-2). Pede o teste e o mutante.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cache velho nunca servido com pedido mudado | `CacheDoGerar.test_pedido_mudado_no_mesmo_contexto_recalcula`; CT-1 (abaixo) | mesmo `Contexto`, pedido regravado entre duas montagens; chave é o conteúdo | passou |
| Lote recusado inteiro quando uma etapa ganha conferida no meio | `FrescorDoGerar.test_conferida_gravada_entre_montar_e_gravar_recusa_sem_gravar`, `test_comeco_do_historico_mudado_recalcula_e_recusa`; CT-2 (abaixo, com o `etapas_conferidas` real) | conferida logo depois do último `montar`; começo do Histórico reescrito; zero arquivos gravados | passou |
| Linha nova que não confere não recusa nem recalcula | `FrescorDoGerar.test_linha_nova_que_nao_confere_grava_sem_recalcular` | linha que não casa `ENTREGA_CONFERIDA` | passou |
| Conferidas calculadas uma vez por lote | `CacheDoGerar.test_lote_calcula_as_conferidas_uma_vez` | 3 destinos, 1 conta | passou |
| Saída igual à base byte a byte | CT-3 e CT-4 (abaixo) | 144 combinações destino x etapa x tipo; lote de 6 | passou |
| Ramo de falha de cada guarda provado por teste e por mutantes | os seis mutantes da spec do PR e a sonda do pedido inexistente | `except` de `historico_do_pedido` | **falhou (A1)** |
| Medida de tempo | CT-4 | lote de 6 e brief único | passou |

## Cenários e resultado real
- **Vermelho antes do verde** (`bin/forge-testes --vermelho b5e825e74906c7c5dfbd463c9de6fcd56b9fb9f2 --modulos test_trilha_forge_check`): `vermelho: base=b5e825e74906 head=f2d326ee571f módulos=test_trilha_forge_check`; revertidos à base `bin/forge-check` e o fragmento. Provam: `CacheDoGerar.test_lote_calcula_as_conferidas_uma_vez` (asserção), `CacheDoGerar.test_pedido_mudado_no_mesmo_contexto_recalcula` (exceção), `FrescorDoGerar.test_comeco_do_historico_mudado_recalcula_e_recusa` (asserção), `FrescorDoGerar.test_conferida_gravada_entre_montar_e_gravar_recusa_sem_gravar` (asserção). Nenhum cai no HEAD. Os outros 12 passam na base (regressão, não prova de regra). `contagem: não prova (passa na base)=12; prova (asserção)=3; prova (exceção)=1`.
- **Mutantes declarados** (`bin/forge-mutante` das duas specs do diff, rev `296f0c586041`, que só soma docs): `v049-brief-gerar-cache`: os seis `morreu` (o do contexto próprio do `montar_brief`, em `bin/forge-check:11771`, por `(erro)` do teste declarado, que passa sem o mutante); `v0479-trilha-forge-check`: os seis `morreu`. Nenhum sobrevivente. `bin/forge-mutante --cobertura --base b5e825e74906c7c5dfbd463c9de6fcd56b9fb9f2`: as três condições do diff (`11771`, `11773`, `11986`) `coberta`, `declarado, não provado` antes da rodada acima.
- **Sondas minhas (mutantes fora da spec, na cópia de `f2d326ee` em `$TMPDIR`; rodada `python3 -m unittest tests.test_trilha_forge_check`)**: sobreviveram o `except` de `historico_do_pedido` sem `OSError`, sem `PedidoFora` e com retorno trocado (as três, A1); sobreviveram também, como equivalentes de comportamento: `antes = []` (só recalcula a mais), segundo `montar_brief` sem `contexto` (só perde o ganho), chave sem `os.fspath(raiz)` (o `realpath` do pedido já a separa), `- {None}` fora de `cobres` (`None` nunca está nas conferidas) e `sorted` fora da mensagem (um só `Cobre:` por lote). Nenhum desses é guarda; só o `except` é.
- **Sonda do pedido inexistente** · `forge-check --raiz <vazia> brief gerar --pedido naoexiste ...` no mutante sem `OSError`: `rc 1`, `FileNotFoundError: ... naoexiste.md`; no head: `rc 2`, `brief gerar: não consegui ler ... naoexiste.md: No such file or directory`. A guarda é real e vale rc=2; só falta quem a proteja.
- **CT-1 · cache velho nunca servido (real, sem o falso de `etapas_conferidas`)**: repositório descartável com a branch `feat/x`, brief selado com `Cobre: E1.1`, e a linha `entrega conferida <sha da branch>` posta no pedido no meio da chamada: com um `montar_brief` já feito, o 2.º recalcula (a chave é o conteúdo), `rc 1`, `E1.1 já tem entrega conferida ... (K-166)`. Igual à base (a base recalcula sempre).
- **CT-2 · lote recusado inteiro, com o `etapas_conferidas` real**: o mesmo repositório, 2 destinos, a conferida gravada logo depois do 2.º `montar_brief`. Base: `rc 0`, grava `lote-dev-exemplo-2.md` e `-3.md` (o defeito que o PR fecha). Head: `rc 1`, `brief gerar: recusado: E1.1 ganhou entrega conferida enquanto o lote era montado; nada gravado (K-166)`, pasta de briefs só com o brief de antes.
- **CT-3 · saída igual à base, brief único**: `cmd_brief_gerar` em processo, base e head, sobre uma cópia do pedido v049 inteiro (4,8 mil linhas): 8 etapas x 6 destinos x 3 tipos = 144 chamadas. Diferenças em retorno, stdout e stderr: 0.
- **CT-4 · saída igual à base e medida, lote**: lote de 6 briefs de `E1.2199` para o qa-engineer sobre o pedido v049, `--gravar`, 3 rodadas por lado, na mesma janela de carga. Os 6 arquivos de cada lado saem iguais bytes a bytes, menos o caminho da cópia que o brief cita (a linha de `CLONE-NOME-UNICO`, que usa a raiz da chamada); stdout e stderr iguais fora o número do brief. Tempo por lote: base 15,2 / 14,6 / 14,4 s; head 13,5 / 8,4 / 8,2 s (a 1.ª rodada do head veio fria). Brief único: 0,31 s por chamada na base e 0,39 s no head nas 144 chamadas (45,2 s contra 56,7 s no total), dentro do ruído da carga; sem ganho nem perda perceptível, como o corpo do PR diz.
- **Falha nos meus testes ad hoc, registrada**: a rodada de CT-4 gravou 36 arquivos `v049-qa-engineer-511.md` a `-546.md` em `~/.forge-contrib/docs/briefs/` (o `gravar` numera pelo contrib real, mesmo com o pedido numa cópia). Eles são meus, não estão selados no `## Histórico`, e o hook me nega apagá-los (pasta do Jarvis, R-BRIEF); peço ao Jarvis que os apague.

## Fora do que testei
- O oráculo automático de equivalência byte a byte (A3 do review) e `bin/forge_check_brief_cache.py` fora de `PROTEGIDOS` (A2 do review) são do review; não os repito.
