---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-varredura-teste-declarado
commit: b2ac381d9b120904cc6aa685a3bdc9122ff6a521
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (PR 1542, E1.2438: cartão do teste declarado na varredura de dívida)

Head testado: b2ac381d (base b6ae261d). Primeira rodada: o diff inteiro (scripts/varredura-divida.py, tests/test_varredura_divida.py, spec tests/mutantes/v049-varredura-teste-declarado.json, changelog.d).

- ci: b2ac381d9b120904cc6aa685a3bdc9122ff6a521 verde

Comentário: `gh pr checks 1542` no head: suíte 1/10 a 10/10, mutação (specs do diff) e (lista das specs), instalação, catraca (conferência), teto de pulados, pareceres, passos e verificações longas verdes; só `bateria (espera parecer)` pendente, à espera deste parecer.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.2386: teste declarado que não resolve vira o cartão "corrigir o teste declarado do id em spec" | `Varredura.test_lista_cada_achado_em_ordem_estavel` (fixture com teste inexistente) | teste da spec sem a função (C sem test_sumiu) | passou; cai na base (vermelho) |
| Achado de trecho segue "atualizar o trecho" | mesmo teste (três achados de trecho inalterados) | trecho com 0 e 2 ocorrências e arquivo ausente | passou |
| Contagem do fixture | mesmo teste (9 para 10) e `test_copias_abaixo_do_limite_ou_fora_do_forge_nao_se_listam` (8 para 9, sem cópias) | total de achados com e sem a linha de cópias | passou; conferida: +1 achado (o do teste declarado) nos dois |
| Mutação da guarda | spec v049-varredura-teste-declarado (único mutante) | inversão da condição | morto |

## Provas
- Vermelho antes do verde: `bin/forge-testes --vermelho b6ae261d --modulos tests.test_varredura_divida` (rodado por mim): `vermelho: base=b6ae261de659 head=b2ac381d9b12 módulos=test_varredura_divida`; `test_lista_cada_achado_em_ordem_estavel · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=12; prova (asserção)=1`; revertidos à base: scripts/varredura-divida.py e changelog.d.
- Módulo no head: `python3 -m unittest tests.test_varredura_divida`: Ran 13 tests, OK.
- Mutante: o `bin/forge-mutante` local recusou (semáforo da máquina: load1/nproc 1.00, teto 0.75), nada executado. Vale o check de CI `mutação (specs do diff)` da spec v049-varredura-teste-declarado, pass no head (20s, run 49667880012); o log do job não pude ler (download bloqueado no sandbox). À mão, numa cópia do head em TMPDIR, apliquei a troca da spec (`if not medida.startswith(...)`): o teste declarado falha (FAILED failures=1), mutante morto.
- `bin/forge-mutante --cobertura --base b6ae261d`: `coberta · scripts/varredura-divida.py:80 · tests/mutantes/v049-varredura-teste-declarado.json · declarado, não provado`. Uma linha de guarda mudada, um mutante.
- Fronteira sem bloqueio: `TESTE_DECLARADO` é prefixo de texto do forge-mutante; se aquela mensagem mudar, o fixture cai (acoplamento de propósito, serve de alarme).
