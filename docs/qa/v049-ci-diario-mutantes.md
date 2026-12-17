---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ci-diario-mutantes
commit: a0d80dc3b4ed8b4f9e2577a5d96014d23ad03df7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 (PR 1553, E1.2467), spec m15-provas-gera

- ci: a0d80dc3b4ed8b4f9e2577a5d96014d23ad03df7 verde
`gh pr checks 1553` no a0d80dc3: suíte 1/10 a 10/10, instalação, teto de pulados, `mutação (specs do diff) (tests/mutantes/m15-provas-gera.json)`, `catraca` e `catraca (conferência)` verdes; só `bateria (espera parecer)` pendente, que espera este parecer. O head da branch avançou para f25770e1 só com o parecer de segurança (docs/security/); o código testado é o a0d80dc3.

## Escopo
Diff da entrega (2 arquivos): `tests/mutantes/m15-provas-gera.json` (o mutante da guarda de `espera_da_pq` passa a casar `return None if motivo else espera_do_script`; o da guarda de `bin/forge_provas.py` passa a apontar esse arquivo) e o fragmento de changelog. Sem código de produção e sem teste novo, então não há vermelho/verde de teste: a prova é a rodada dos mutantes antes e depois. O `para` dos dois não mudou (nenhum mutante afrouxado); 15 mutantes, nenhum apagado.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Spec m15 dá rc=1 antes | `bin/forge-mutante` com a spec da develop (blob de origin/develop) sobre o código do a0d80dc3 | guarda de `provas gerar` sem mutante que a cubra | passou: rc=1, dois sobreviventes em `bin/forge-check:12700` e `:12701` |
| Spec m15 dá rc=0 depois | `bin/forge-mutante tests/mutantes/m15-provas-gera.json` no a0d80dc3 | idem | passou: rc=0, os 15 morreram (a guarda de espera em `bin/forge-check:7891`, a de `ler_espera` em `bin/forge_provas.py:33`) |
| Diagnóstico das 41 specs bate com o log do diário de 16/12 | log do run 49689865128 (`gh run view --log-failed`) contra o corpo do PR | n/a | passou: ver abaixo |

## Vermelho antes do verde (mesmo código, spec antiga contra spec nova)
Antes (spec da develop, `spec=06ccdf5cda60...`): rc=1; sobreviveram o mutante de `bin/forge-check:12700` e o de `bin/forge-check:12701`; os outros 13 morreram.

Depois (spec do PR, `spec=c3858e892496...`), saída completa:
```
morreu · bin/forge_provas.py:31
morreu · bin/forge-check:7875
morreu · bin/forge-check:7875
morreu · bin/forge_provas.py:23
morreu · bin/forge_provas.py:23
morreu · bin/forge_provas.py:23
morreu · bin/forge-check:7886
morreu · bin/forge-check:7891
morreu · bin/forge_provas.py:33
morreu · bin/forge_provas.py:34
morreu · bin/forge_provas.py:45
morreu · bin/forge_provas.py:58
morreu · bin/forge-check:13576
morreu · bin/forge_provas.py:63
morreu · bin/forge-check:7865
rc=0
```
O antes é idêntico ao do log do diário: mesma spec (sha `06ccdf5c...`), sobreviventes nas mesmas linhas `:12700` e `:12701`, o de `:7865` morto.

## Diagnóstico das 41 specs contra o log do diário
- O run 49689865128 teve falha nas partes 2 e 3 dos mutantes (parte 1 verde), como diz o PR.
- Contagem de `forge-mutante: pedido=` no log: 21 na parte 2 e 20 na parte 3 = 41, igual às listas do PR (21 + 20).
- As únicas falhas do log: parte 3, `m15-provas-gera.json` (dois sobreviventes); parte 2, `v0480-d3-teste-enfraquecido-8.json` (um sobrevivente em `tests/catraca.py:866`). Bate com a tabela "Specs que quebram o diário" do PR.
- A causa da m15 (spec desatualizada pelo refactor FILA-31 F6, AR-12) se confirma: o sobrevivente reproduzido localmente cai na cópia da conferência em `bin/forge-check:12700/12701`.
- Não reproduzi o tempo por spec das 39 restantes (o PR as mede; o log mostra que passaram no runner).

## Limites e observações
- A parte 2 do diário segue vermelha no dia da fatia até o sobrevivente de `tests/catraca.py:866` morrer: cartão já aberto como E1.2469 (outra branch). Não bloqueia este PR, que declara tratar só a m15.
- As linhas 12700/12701 de `bin/forge-check` (conferência das provas no `entrega`) ficam sem mutante declarado, como o PR avisa; não eram o alvo da spec.
- Janela de carga não se aplica (sem teste de velocidade nem E2E). Uma rodada local foi recusada por carga (rc=2, teto 0.75) e repetida com folga; o veredito acima é da rodada que rodou.
