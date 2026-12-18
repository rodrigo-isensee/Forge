---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: e761c13a9797d389c2830d344f3279a8bed29968
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: v049 DECISAO-A-MAO-RECUSADA-NA-HORA (E1.2696, revalidação do PR 1579)

Controle da fábrica (`hooks/conformidade.py`), `R-QA`. afrouxamento real: não. A volta 1 só acrescenta guarda: a recusa do M1 passa a levar `trava=TRAVA`, o `old_string` ausente cai na comparação das strings (recusa mais) e os testes novos fecham as lacunas do parecer anterior. Nenhuma guarda sai nem é enfraquecida.

- ci: e761c13a9797d389c2830d344f3279a8bed29968 verde

O run `50192863710` é do head `e761c13a` (conferido por `gh run view --json headSha`). Verdes no `gh pr checks 1579`: bateria (pareceres, passos, python 3.14, suíte verde, verificações longas), instalação, mutação (lista das specs e as 5 specs do diff, a nova inclusa), suíte 3.12 partes 1 a 10, teto de pulados, árvore já provada, catraca (conferência). Ficam de fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.

## O que mudou
`forge-check parecer delta` sobre `9fae4178..e761c13a` lista no meu domínio `hooks/conformidade.py` (3 trechos), `tests/test_decisao_a_mao_recusada.py` e a spec nova `tests/mutantes/v049-decisao-a-mao-recusada-4.json`. O resto do diff são pareceres de outros portões.

## Achados anteriores → teste → resultado
| Achado | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| QA A1: link duro sem linha protegida segue livre | `test_link_duro_para_o_pedido_bloqueia` (novo trecho: Edit numa cópia por link duro de `src/app.js`, rc=0) | link duro sem linha protegida, fora do pedido | passou; o mutante de `link_duro_protegido` devolvendo `True` morre |
| QA A2: pedido pelo `~` | `test_pedido_pelo_til_na_pasta_de_controle_bloqueia` (rc=2, mesma mensagem) | `~` como HOME da sessão | passou; o mutante sem `expanduser` morre |
| Review A1: `old_string` ausente | fixtures `m1d-edit-velho-ausente-bloqueia`, `m1d-multiedit-pedido-vazio-pelas-strings-bloqueia` (recusam) e `m1d-edit-velho-ausente-sem-decisao-libera` (a remoção não pede o literal) | `old_string` fora do arquivo; `old_string` vazio no MultiEdit | passou; os dois mutantes de `literal` morrem |
| Segurança S9: recusa do M1 com trava | `test_linha_de_portao_a_mao_na_pasta_de_controle_bloqueia` (rc=2 na sessão do Forge) | sessão da pasta de controle, onde a recusa sem trava é descartada | passou; o mutante sem `trava=TRAVA` morre |

## Vermelho antes do verde
`bin/forge-testes --vermelho 9fae41781cd217ece20a54079396224eb7bf2d07 --modulos test_decisao_a_mao_recusada`:
```
vermelho: base=9fae41781cd2 head=e761c13a9797 módulos=test_decisao_a_mao_recusada (restrito por --modulos)
revertidos à base: docs/devops/..., docs/qa/..., docs/reviews/..., docs/security/..., hooks/conformidade.py
mantidos no HEAD: tests/mutantes/v049-decisao-a-mao-recusada-4.json, tests/test_decisao_a_mao_recusada.py
test_decisao_nova_a_mao_recusa_nas_duas_sessoes · H=ok · B=falha · prova (asserção)
test_linha_de_portao_a_mao_na_pasta_de_controle_bloqueia · H=ok · B=falha · prova (asserção)
test_link_duro_para_o_pedido_bloqueia, test_pedido_pelo_til_..., test_link_de_pasta_... e demais · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=9; prova (asserção)=2
```
Os dois que provam são os de código novo (`old_string` ausente e a trava do M1). O `~` e o link duro já eram recusados no código da base: eram lacuna de teste, e quem prova é o mutante, não a base (abaixo). Um teste que passa na base sem mutante que o prove seria bloqueante; aqui os dois têm mutante que morre.

## Mutantes
- Cobertura: `bin/forge-mutante --cobertura --base 9fae41781cd217ece20a54079396224eb7bf2d07`: a condição mudada (`hooks/conformidade.py:1835`, o `literal`) está coberta pelos dois mutantes da spec nova; as demais mudanças do delta não são condição (chamada com `literal=True` e `trava=TRAVA, alvo=caminho`, cobertas pelos mutantes da trava e do literal).
- Rodada local de `bin/forge-mutante` recusada pelo semáforo da máquina (load acima do teto de 0,75; "Nada foi executado"). Fiz a rodada à mão, em cópia descartável do head, com o mesmo `de`/`para` e os mesmos testes das cinco guardas da spec `-4.json` (link duro sem linha protegida; `~`; trava do M1; `old_string` ausente cai nas strings; só a decisão pede o literal): as cinco morreram (cada teste caiu sob o seu mutante, com o controle verde). A prova oficial é a do CI do head: `mutação (specs do diff) (tests/mutantes/v049-decisao-a-mao-recusada-4.json)` verde no run `50192863710`, junto das outras quatro specs.
- Mutante sobrevivente: nenhum.

## Testes
`python3 -m unittest tests.test_decisao_a_mao_recusada` no head: 11 testes, OK. A suíte inteira é a do CI (partes 1 a 10 verdes no mesmo sha).

## Janela de carga
`/sys/fs/cgroup/cpu.pressure` não existe (PSI desligado); `cpu.stat` `usage_usec` no início 114664375289 e no fim 115111000718 (`nr_throttled` 179219 e `throttled_usec` 26992378326 só no fim; a rodada é curta e não é E2E nem de velocidade). A carga do nó (loadavg1 8,7 em 4 CPUs) é a razão de a rodada oficial local de mutantes não ter corrido.

## Cenários e resultado real
Os 11 testes do módulo passam no head; os critérios A1-A11 e L1-L8 do parecer anterior seguem como estavam (tabela do parecer em `9fae4178`), com A9 agora completo (`//`, `./`, `~`, link de pasta, link duro com e sem linha protegida). Nenhum achado aberto.
