---
tipo: qa
contrato: 1
pedido: v051
branch: melhoria/v051-erros-le-arquivados
commit: a9fd9420f6b3e06c5acc7cfdff77e20fd8586f65
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: v051 (E2.4, PR 1404, E2.1)

Passada única, classe C, no head de código a9fd9420 (o 886413f6 acima dele só traz o parecer do review).

- ci: a9fd9420f6b3e06c5acc7cfdff77e20fd8586f65 verde (run 48773384408, success; no head de parecer 886413f6, run 48814767523, `gh pr checks 1404`: tudo verde, suíte 1/10 a 10/10, instalação, verificações longas, teto de pulados; pendente só `bateria (espera parecer)`, que espera este parecer)
- Local, só os afetados: `python3 -m unittest tests.test_forge_erros` → 59 testes, OK.
- TETO: `TETO, TETO_DO_HISTORICO = 1_000_000, 8_000_000` em bin/forge_erros.py:20; nenhuma linha com `TETO =` mudou no diff contra 34899e71; o arquivo tem 19586 bytes.

## Vermelho antes do verde
`forge-testes --vermelho` não foi usado; feito à mão numa cópia: bin/forge_erros.py do Base-sha 34899e71 com os testes do head. `tests.test_forge_erros.PedidosArquivados`: FAILED (failures=3): `test_erro_do_historico_arquivado_conta_com_a_chave_do_pedido`, `test_arquivado_acima_do_teto_vira_motivo`, `test_arquivado_no_teto_ainda_e_lido`. Os três provam; no head passam.

## Mutantes (tests/mutantes/v051.json, M1 a M3)
`bin/forge-mutante` recusou por carga (load1/nproc 1.00 no teto 0.75; "Nada foi executado"). Apliquei à mão, um por cópia, o `de` → `para` exato da spec (cada `de` existe uma vez), e rodei `tests.test_forge_erros`:
- M1 (sem `arquivo/*.md`): morreu, 3 falhas (os 3 testes de PedidosArquivados).
- M2 (`!=` → `==`): morreu, 5 falhas (os 3 de PedidosArquivados mais `test_pedido_como_link_vira_motivo` e `test_leitura_que_falha_devolve_none_com_o_motivo`); inclui os testes que a spec declara.
- M3 (`ler(arq, 2 * TETO)`): morreu, 1 falha: `test_arquivado_acima_do_teto_vira_motivo`, o declarado.

Conferência da lista contra o diff: as linhas de guarda mudadas são o glob, o desvio `arq.parent != pasta` e a leitura com teto; a troca da chave (`pedido`) é a do M52 de tests/mutantes/v048-forge-erros-8.json, que o review aplicou à mão no a9fd9420 e morreu. Sem linha de guarda sem mutante.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E2.1: erro do histórico arquivado conta, com a chave do pedido de origem | test_erro_do_historico_arquivado_conta_com_a_chave_do_pedido | chave sem o sufixo `-historico-<n>`; falta na retro é apontada | passou |
| E2.1: mesmo teto por arquivo, acima vira motivo | test_arquivado_acima_do_teto_vira_motivo | TETO + 1 byte (corpo acima do teto) | passou |
| E2.1: arquivado no teto ainda é lido | test_arquivado_no_teto_ainda_e_lido | exatamente TETO bytes | passou |
| TETO de 1000000 não sobe (decisão do dono) | leitura de bin/forge_erros.py:20 e do diff | n/a | passou |

Bordas vistas no código, sem defeito: `pasta.glob("arquivo/*.md")` não desce em subpastas e tolera a ausência da pasta `arquivo/`; arquivo de nome começando por `_` segue ignorado.
