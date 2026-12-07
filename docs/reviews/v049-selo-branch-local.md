---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selo-branch-local
commit: b41d95fbb52a325a916c0a61fd73ed6d026758b2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049-selo-branch-local (PR 1284, E1.720; review E1.760)

1.ª rodada, diff `17c9e53d..b41d95fb` inteiro (5 arquivos, +82 -4; código: 4 linhas em `bin/forge-check`, dentro do H1).

## Provas
- ci: b41d95fbb52a325a916c0a61fd73ed6d026758b2 verde
- ci, detalhe: `gh pr checks 1284` rc 0; run 47608162275 no b41d95fb com as 10 partes da suíte, passos, verificações longas, python 3.14, instalação, teto de pulados, árvore já provada e `bateria (suíte verde, falta parecer)` em `pass`; `catraca` e `catraca (conferência)` em `pass` (run 47651182293, depois do rótulo e do título); só `bateria (espera parecer)` pendente, que espera os pareceres
- testes do diff: `python3 -m unittest tests.test_selo_e_entrega.SeloDeBranchSoLocal tests.test_etapa_do_brief.QuatroDefeitosDoScript`, 26 testes OK
- mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v049-selo-branch-local.json` no b41d95fb: o mutante da guarda `bin/forge-check:9144` (tira o `conferido`) morreu; `--cobertura --base 17c9e53d`: essa guarda, a única nova, coberta pelo arquivo de mutantes
- ramos de falha com teste de comportamento: sem rede (remoto não conferido, o teste que mata o mutante), etapa `pr` e branch atrás no remoto seguem reprovados (`SeloDeBranchSoLocal`, três testes)

## Regra afrouxada
| Regra | Antes | Depois | O que segura | Decisão |
|---|---|---|---|---|
| R-BRIEF (pré-condição `commit:` do selo, caso de abuso 8 da versao-034 E2) | branch ausente de `origin` reprovava o selo em toda etapa que não é `codigo` | nas etapas `review`, `seguranca` e `qa`, com o `git ls-remote` conferido e a branch ausente, sai `aviso: commit:` e o `Revisar-sha:` grava a ponta local | sem rede, etapa `pr`/merge e branch atrás seguem reprovadas; o `forge-check pr` lê os pareceres de `origin` e exige o `commit:` igual ao `Revisar-sha:` ancestral do head | DECISÃO DO DONO 2026-12-06 08:00 ("1a"); rótulo `afrouxa-regra` no PR |
| R-CONFORMIDADE (bloqueio do selo vira aviso) | `commit:` bloqueava | `aviso: commit:` não bloqueia, só nesse caso | idem; o aviso manda enviar antes do PR | idem |

## Leitura
- Faz o que o cartão pede, sem mais: a condição nova fica antes do ramo `so_pareceres_a_frente` e só cobre `conferido and not remota`; o ramo `remota` presente e atrás não muda.
- O `Revisar-sha:` com a ponta local já era o comportamento do `sha_a_revisar`; o teste confirma o sha40 no brief e na saída.
- Ajuda (`bin/forge-check:88`), docstring e changelog atualizados; o teste antigo (`tests/test_etapa_do_brief.py:591-593`) troca o esperado de reprovado para aviso, que é o afrouxamento declarado no título e no PR.
- O corpo do PR ainda diz que nenhuma DECISÃO DO DONO cobre o afrouxamento; a decisão de 06/12 08:00 já cobre (ajuste de texto, não bloqueia).

## Achados
- A1 (recomendado) changelog.d/v049-selo-branch-local.md:2 · afrouxamento com medida (esperas por branch vazia = 0) e sem critério de reversão nem vencimento (R-DECISAO); registre quando volta a reprovar, por exemplo um parecer selado sobre ponta que nunca chegou ao remoto.
- A2 (recomendado) bin/forge-check:9144 · por leitura, não reproduzido: com a branch só local, o `forge-copia clone --branch` do brief do portão parte de origin/develop, e o revisor não tem o Revisar-sha; o fim fecha (forge-check pr), mas o brief poderia avisar ou pedir o envio antes de delegar.

## Parecer
Aprovado. Mudança pequena e localizada (uma guarda em `estado_do_commit`), com o ramo que passa provado nas três etapas de parecer e os três ramos de falha com teste de comportamento; o mutante da guarda morre e o CI do head está verde. O afrouxamento de R-BRIEF e R-CONFORMIDADE está declarado no título, coberto pela decisão do dono de 06/12 e pelo rótulo; o controle de fim (`forge-check pr` pelos pareceres de `origin`) não muda. A1 e A2 viram cartões depois do merge.
