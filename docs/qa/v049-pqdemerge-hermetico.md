---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pqdemerge-hermetico
commit: ecf6af7b69c50c578bf666c05eb849ffc10829ae
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 (E1.3267, PR 1649: PqDeMerge hermético)

Diff lido contra o Base-sha 2409765: `tests/test_volta_por_delta.py` (só `setUp` e `gerar` da classe `PqDeMerge`) e o fragmento de changelog. Sem código de produção e sem guarda mudada, então não há mutante a declarar.

O conserto em si está certo. O que reprova é o CI do head, vermelho por outro teste da mesma classe de defeito (ver A1).

## Achados
- A1 (bloqueante) tests/test_forge.py:5552 · `ConferirBrief.test_gerar_cita_as_decisoes...` chama `brief gerar` contra o origin real e caiu no CI do head (BRIEF-BASE-ATUAL-CONFERIDO: local 2409765, remoto 972c636, a develop andou). Mesma causa do E1.3263; a `bateria` e a parte 3/10 ficam vermelhas e o merge não passa.

## Critério → teste → resultado
O pedido é um conserto sem `CA-n`; as obrigações vêm do brief.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O teste falha no código antigo com o `origin/develop` local atrás do remoto e passa no novo | `prova.sh` do autor, rodado por mim na cópia de revisão | remoto à frente do rastreio local | passou: novo OK; antigo 3 falhas (`codigo`, `review` e o caso) |
| O caso segue provando o PQ por ancestralidade da base | `PqDeMerge` (2 testes) local, mais mutante à mão em `pq_de_merge` (`--is-ancestor` trocado) | texto do PQ de merge | passou: sem mutante OK; com mutante 2 falhas (morreu) |
| CI do head verde | `gh pr checks 1649` | n/a | reprovado: `bateria` e `suíte (python 3.12, parte 3/10)` falharam (A1) |

## Cenários e resultado real
- Vermelho antes do verde: a prova do autor, rodada por mim com o clone novo e o remoto do teste. O `origin/develop` local ficou em 8f464fa e o remoto andou. Teste novo: `OK`. Teste antigo (develop 2409765): `FAILED (failures=3)`.
- `python3 -m unittest tests.test_volta_por_delta.PqDeMerge`: `Ran 2 tests ... OK`.
- Mutante à mão (cópia em `$TMPDIR`, `bin/forge-check` linha 11653, `--is-ancestor` virou `--is-descendant`): `FAILED (failures=2)`. O caso guarda o texto do PQ.
- CI no head ecf6af7: o resto verde; `bateria` falhou em 5s por depender das partes, e a 3/10 falhou em `tests/test_forge.py:5552`, cuja saída é `brief gerar: recusado: origin/develop local em 2409765 e o remoto em 972c636 ... (BRIEF-BASE-ATUAL-CONFERIDO)`. Não é falha de infraestrutura, então não pede `gh run rerun`. Hoje o remoto da develop está em 972c636 e o teste voltaria a cair.
- Recomendado do review (subteste afirmar o motivo da recusa): confirmo; ele fica no cartão do review e não bloqueia.

Para sair: tornar hermético também esse teste de `test_forge.py` (remoto próprio, como no `PqDeMerge`) e rever se outros testes chamam `brief gerar` sem isolar o origin. Dono sugerido: o autor do conserto.
