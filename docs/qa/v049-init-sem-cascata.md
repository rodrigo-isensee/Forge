---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-init-sem-cascata
commit: 6b36346060d5c0423d6f065d99dfe2518af3384b
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049, PR 1478 (forge-init sem a troca em cascata)

Revalidação (volta 1) no delta `c070656b..6b363460`. A 1.ª rodada (escopo completo, diff `f8fdb2ce..c070656b`) reprovou só pelo A1; o resto dela vale e está resumido abaixo. `bin/forge-init` não mudou no delta.

- ci: 6b36346060d5c0423d6f065d99dfe2518af3384b verde

## Critério → teste → resultado
Não há especificação de UX nem `CA-n` (correção de fábrica); as obrigações são o pedido C1 (E1.2106) e `R-QA`.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| C1: valor com outro marcador entra como digitado (sem cascata) | `ForgeInit.test_valor_com_outro_marcador_entra_como_digitado` | marcador dentro do valor; `&`, `\|`, `\1` literais | passou; falha na base (1.ª rodada) |
| C1: arquivo do modelo passa pelo preenchimento | mesmo teste + mutante de cópia crua | arquivo sem troca | passou; mutante morreu |
| Marcador de instalar trocado pelo comando da stack | `ForgeInitGravaOComandoDeInstalar` (âncora realinhada) | marcador na lista de chaves | passou; mutante morreu |
| Valor não ASCII entra sem perda | `ForgeInit.test_valor_nao_ascii_entra_como_digitado` | acento, CJK | passou; mutante M3 morreu (A1 resolvido) |
| Valor vazio | sondagem à mão (1.ª rodada, CT-02) | vazio | passou |
| Resto do modelo igual ao de antes | sondagem à mão (1.ª rodada, CT-06) | árvore inteira, modos | idêntico |

## Revalidação (delta `c070656b..6b363460`)
Delta no domínio do QA: o teste `ForgeInit.test_valor_nao_ascii_entra_como_digitado` e o mutante M3 na spec do pedido. O A1 (bloqueante) está resolvido.
- `python3 -m unittest tests.test_forge.ForgeInit`: `Ran 14 tests ... OK`. `python3 -m unittest tests.test_prepush_k152.ForgeInitGravaOComandoDeInstalar`: `Ran 3 tests ... OK`.
- Mutante M3 (`os.fsencode(v)` por `v.encode("ascii","ignore")`) à mão, em cópia descartável de `git archive` do head: o teste novo cai (`FAILED (failures=1)`, o CLAUDE.md perde acento e CJK); o teste antigo `test_valor_com_outro_marcador_entra_como_digitado` passa sob o mesmo mutante (`OK`), então o teste novo é o que prova a guarda. Vermelho antes do verde: essa falha sob o mutante.
- `bin/forge-mutante` recusou por carga (`load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`) e o semáforo da máquina não grava no sandbox; não contornei, e a troca foi feita à mão como acima. M1 e M2 não mudaram no delta e morreram na 1.ª rodada.
- CI: `gh pr checks 1478` no head `6b363460` com tudo verde fora `bateria (espera parecer)`, que espera este parecer.
- Janela de carga: sem E2E nem medida de velocidade; a carga de início (`load1/nproc` 1.00, acima do teto 0.75) é o que levou à troca à mão.
